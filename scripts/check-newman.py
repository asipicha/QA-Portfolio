"""Verify Newman request and assertion counts; all requests must execute successfully."""
import json,sys
r=json.load(open(sys.argv[1]))['run']
requests=r['stats']['requests']; assertions=r['stats']['assertions']
print({'requests':requests,'assertions':assertions,'failures':len(r['failures'])})
if requests['total']!=25 or requests['failed'] or assertions['failed'] or assertions['total']<25 or r['failures']:sys.exit(1)
