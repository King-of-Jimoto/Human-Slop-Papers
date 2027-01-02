"""GAN Algorithm 1 symbol check and Table 1 bold maxima."""
# Section 3: p_z = noise prior, p_g = distribution of G(z) over data space.
algorithm1_noise_prior = "p_g(z)"   # printed twice in Algorithm 1
defined_noise_prior = "p_z(z)"      # Section 3 and Eq. (1)
print(f"algorithm1={algorithm1_noise_prior} defined={defined_noise_prior}")
tfd = {"DBN":1909, "Stacked CAE":2110, "Deep GSN":1890, "Adversarial nets":2057}
mnist = {"DBN":138, "Stacked CAE":121, "Deep GSN":214, "Adversarial nets":225}
print(f"tfd max={max(tfd.values())} adversarial={tfd['Adversarial nets']} both bold in table")
print(f"mnist max={max(mnist.values())} adversarial={mnist['Adversarial nets']} (control)")
assert algorithm1_noise_prior != defined_noise_prior
assert max(tfd.values()) == 2110 > tfd["Adversarial nets"]
print("Algorithm 1 p_g(z) contradicts the Section 3 definition p_z(z)")
