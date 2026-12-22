import sys,json;sys.path.insert(0,'src')
from seqs import SEQ
json.dump({k:v[0] for k,v in SEQ.items()},open('counts.json','w'))
