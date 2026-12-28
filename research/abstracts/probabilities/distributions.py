"""Two-sided Student t and upper-tail F and chi-square probabilities."""
import math


def beta(a, b, x):
  """Regularized incomplete beta, with symmetry and a continued fraction."""
  if x == 0 or x == 1:
    return float(x)
  if x > (a+1)/(a+b+2):
    return 1-beta(b, a, 1-x)
  factor = math.exp(math.lgamma(a+b) - math.lgamma(a) - math.lgamma(b)
                    + a*math.log(x) + b*math.log1p(-x)) / a
  c = 1.
  d = 1/(1-(a+b)*x/(a+1))
  value = d
  for k in range(1, 5001):
    t = a+2*k
    for term in [k*(b-k)*x/((t-1)*t), -(a+k)*(a+b+k)*x/(t*(t+1))]:
      d = 1/(1+term*d)
      c = 1+term/c
      value *= c*d
    if abs(c*d-1) < 1e-13:
      return value*factor
  raise ArithmeticError('incomplete beta did not converge')


def tail(name, x, df, df2=None):
  if name == 't':
    return beta(df/2, .5, df/(df+x*x))
  if name == 'F':
    return beta(df2/2, df/2, df2/(df2+df*x))
  if x == 0:
    return 1.
  # Upper incomplete gamma recurrence for integer or half-integer shape.
  z = x/2
  a = .5 if df%2 else 1.
  initial = math.erfc(math.sqrt(z)) if df%2 else math.exp(-z)
  logs = (k*math.log(z)-z-math.lgamma(k+1) for k in (a+i for i in range((df-1)//2)))
  return min(1., initial+math.fsum(math.exp(v) for v in logs))
