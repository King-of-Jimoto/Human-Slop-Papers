"""PagedAttention Eq. (4): printed denominator vs softmax."""
import math
for logits in ([0.0, 0.0], [0.0, math.log(2)]):
    paper = [math.exp(x) / math.exp(sum(logits)) for x in logits]
    correct = [math.exp(x) / sum(math.exp(y) for y in logits) for x in logits]
    print(f"logits={[round(x,4) for x in logits]} paper={[round(x,4) for x in paper]} sum={sum(paper):.4f} correct={[round(x,4) for x in correct]}")
    assert abs(sum(correct) - 1) < 1e-12 and abs(sum(paper) - 1) > 0.4
