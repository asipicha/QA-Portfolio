"""Fail if the TRX evidence does not establish all expected passing tests."""
import sys
import xml.etree.ElementTree as ET
root = ET.parse(sys.argv[1]).getroot()
expected = int(sys.argv[2])
c = root.find('.//{*}Counters')
if c is None: sys.exit('TRX counters missing')
actual = {k:int(c.get(k,0)) for k in ('total','executed','passed','failed','notExecuted')}
print(actual)
if actual['total'] != expected or actual['passed'] != expected or actual['failed'] or actual['notExecuted']:sys.exit(1)
