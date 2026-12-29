import json
from pathlib import Path
import torch

torch.set_num_threads(1)
lr, wd, steps = 1e-4, 0.1, 1000
results = dict(torch=torch.__version__, cpu=True, lr=lr, weight_decay=wd, steps=steps)
for dtype, bits in [(torch.bfloat16,0x7f80),(torch.float16,0x7c00)]:
    positive = torch.arange(1,bits,dtype=torch.int16).view(dtype)
    initial = torch.cat([positive,-positive])
    assert torch.isfinite(initial).all() and (initial!=0).all()
    p = torch.nn.Parameter(initial.clone())
    opt = torch.optim.AdamW([p], lr=lr, weight_decay=wd, foreach=False, fused=False)
    p.grad = torch.zeros_like(p)
    opt.step()
    results[str(dtype)+'_one_step_zero_grad'] = dict(total=p.numel(), changed=(initial!=p).sum().item(), nonfinite=(~torch.isfinite(p)).sum().item())
    q = torch.nn.Parameter(initial.clone())
    control = torch.optim.AdamW([q], lr=lr, weight_decay=wd, eps=1e-4, foreach=False, fused=False)
    q.grad = torch.zeros_like(q)
    control.step()
    results[str(dtype)+'_eps_1e-4_control'] = dict(total=q.numel(), changed=(initial!=q).sum().item(), nonfinite=(~torch.isfinite(q)).sum().item())
    assert torch.equal(initial, q)
    decayed = initial.clone().mul_(1-lr*wd)
    results[str(dtype)+'_decay_only'] = dict(total=p.numel(),changed=(initial!=decayed).sum().item())
for dtype in [torch.bfloat16,torch.float16,torch.float32]:
    p = torch.nn.Parameter(torch.ones(2,dtype=dtype))
    opt = torch.optim.AdamW([p], lr=lr, weight_decay=wd, foreach=False, fused=False)
    p.grad = torch.tensor([0.,1.],dtype=dtype)
    for i in range(steps):
        opt.step()
    results[str(dtype)] = dict(zero_grad=str(p[0].item()),unit_grad=p[1].item(),moment1=opt.state[p]['exp_avg'][1].item(),moment2=opt.state[p]['exp_avg_sq'][1].item())
results['ideal_decay']=(1-lr*wd)**steps
results['ideal_second_moment']=1-0.999**steps
assert results['torch.bfloat16_one_step_zero_grad']['changed']==0
assert results['torch.float16_one_step_zero_grad']['nonfinite']==results['torch.float16_one_step_zero_grad']['total']
assert results['torch.float16_eps_1e-4_control']['nonfinite']==0
assert results['torch.float16']['zero_grad']=='nan'
assert results['torch.bfloat16']['unit_grad']==1.0
assert results['torch.float32']['unit_grad']<0.9
Path('result.json').write_text(json.dumps(results,indent=2))
print(results)
