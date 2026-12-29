import json
from pathlib import Path
import torch

rows = []
torch.set_num_threads(8)
for chunks in (1,4):
    ps = [torch.nn.Parameter(torch.zeros((4096//chunks,4096),dtype=torch.float16)) for _ in range(chunks)]
    for p in ps:
        p.grad = torch.full_like(p,15.96875)
    norm = torch.nn.utils.clip_grad_norm_(ps,1.0)
    post = torch.stack([p.grad.double().norm() for p in ps]).norm().item()
    nonzero = sum(p.grad.count_nonzero().item() for p in ps)
    rows.append(dict(chunks=chunks,pre_exact=4096*15.96875,reported=str(norm.item()),post=post,nonzero=nonzero))
assert rows[0]['reported']=='inf' and rows[0]['nonzero']==0
assert rows[1]['reported']!='inf' and rows[1]['nonzero']==4096*4096
print(rows)
Path('matrix.json').write_text(json.dumps(dict(torch=torch.__version__,threads=torch.get_num_threads(),rows=rows),indent=2))
