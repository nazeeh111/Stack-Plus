# Can a lab guarantee a 45% trigger rate?

This is a synthetic problem with an exact, checkable answer. Take only [the readings](pairs.csv) into a new project to try it with your agent. The certificate and verifier reveal the answer.

> Eight detector gates A–H each fire or stay off during an exposure. The table gives exact probabilities for singles and for both gates in each pair firing. All singles are reliable. At most one pair reading can be arbitrary. The new trigger needs at least three hits among A–E and at least one among F–H. Does it fire on at least 45% of exposures? Find the tightest possible lower and upper probabilities, with evidence for both.

## Check the answer

From the repository root run `python3 examples/detector/verify.py`. It uses the Python standard library. The result is **37/1134 to 41/63**, about **3.26% to 65.08%**. The lab cannot promise 45%.

1. **Locate the unreliable pair.** For bits X, Y, Z, the inequality XY + XZ − YZ ≤ X holds on every exposure. The readings violate it twice. In units of 1/42, AF + BF − AB is 19 while F is 18. BE + BF − EF is 20 while B is 19. Only BF appears in both conflicts. It must be the bad pair.
2. **Bound every distribution.** The two polynomials in [the verifier](verify.py) use only known singles and pairs after expanding the products. Every admissible distribution gives them the same means. The verifier checks the polynomials against the trigger on all 256 possible exposures. Taking expectations gives a lower and an upper bound for any dependence between gates.
3. **Prove each endpoint is possible.** The [certificate](certificate.json) gives two distributions. Each bit string lists A through H, and omitted states have zero mass. The verifier checks nonnegative mass, normalization, every reliable measurement and equality between each endpoint and its corresponding bound.

The polynomials serve as dual certificates for linear optimization over the 256 state probabilities. Once supplied, they can be checked with fractions alone. The verifier checks this fixed example. Different data may need different certificates.
