"""
Monitor licensed, used and free FortiSASE endpoint seats.
"""
from datetime import datetime, timezone
import math
import time
from cmk.agent_based.v2 import AgentSection, CheckPlugin, Metric, Result, Service, State
from ..lib.common import expiry_timestamp, parse_json, parse_license


def discover_license(section_fortisase_license, section_fortisase_forticare=None):
    """
    Discover the seat allocation service when its section is returned.

    Input:
        section_fortisase_license: Parsed seat allocation or None.
        section_fortisase_forticare: Optional contract end dates.

    Output:
        One license service, including an invalid response requiring attention.

    """
    if section_fortisase_license is not None:
        yield Service()


def check_license(section_fortisase_license, section_fortisase_forticare=None):
    """
    Report seat usage and the next FortiCare expiry or the latest past expiry.

    Input:
        section_fortisase_license: Validated seat counts or None.
        section_fortisase_forticare: Optional dictionary of contract end dates.

    Output:
        Yields seat metrics and a utilization result with the UTC expiry date or unknown.

    """
    section = section_fortisase_license
    if section is None or section.seats is None or section.used is None:
        yield Result(state=State.UNKNOWN, summary='Missing or invalid license seat data')
        return
    seats, used = section.seats, section.used
    usage = used / seats * 100 if seats else None
    if usage is not None and not math.isfinite(usage):
        yield Result(state=State.UNKNOWN, summary='Invalid license seat utilization')
        return
    free = max(0, seats - used)
    if usage is None:
        state = State.CRIT if used else State.WARN
        summary = f'No licensed seats, used: {used}'
    else:
        state = State.CRIT if usage >= 100 else State.WARN if usage >= 90 else State.OK
        summary = f'Seats: {seats}, used: {used}, free: {free}, utilization: {usage:.1f}%'
    expiry = 'unknown'
    if isinstance(section_fortisase_forticare, dict):
        dates = section_fortisase_forticare.get('end_dates')
        if isinstance(dates, list) and dates:
            timestamps = [expiry_timestamp(value) for value in dates]
            if None not in timestamps:
                now = time.time()
                selected = min((ts for ts in timestamps if ts >= now), default=max(timestamps))
                expiry = datetime.fromtimestamp(selected, timezone.utc).date().isoformat()
    yield Result(state=state, summary=f'{summary}, Expiry date: {expiry}')
    yield Metric('fortisase_license_seats', seats)
    yield Metric('fortisase_license_used', used)
    yield Metric('fortisase_license_free', free)
    if usage is not None:
        yield Metric('fortisase_license_usage', usage, levels=(90, 100))


agent_section_fortisase_forticare = AgentSection(name='fortisase_forticare', parse_function=parse_json)
agent_section_fortisase_license = AgentSection(name='fortisase_license', parse_function=parse_license)
check_plugin_fortisase_license = CheckPlugin(
    name='fortisase_license', service_name='FortiSASE License',
    sections=['fortisase_license', 'fortisase_forticare'],
    discovery_function=discover_license, check_function=check_license)
