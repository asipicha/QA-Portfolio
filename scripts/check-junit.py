"""Reject missing tests, failures, errors and skipped results; use actual JUnit data."""
import sys
import xml.etree.ElementTree as ET
path, expected = sys.argv[1:]; expected = int(expected)
root = ET.parse(path).getroot()
cases = root.findall('.//testcase')
failed = [c.get('name') for c in cases if any(c.find(t) is not None for t in ('failure','error','skipped'))]
print(f'Actual JUnit cases: {len(cases)}; expected: {expected}; failed/error/skipped: {len(failed)}')
if failed: print('\n'.join(failed))
if len(cases) != expected or failed: sys.exit(1)
