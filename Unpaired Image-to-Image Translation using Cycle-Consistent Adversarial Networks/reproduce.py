"""CycleGAN Sec. 5.2 vs Appendix 7.1 artist dataset sizes."""
body = {"Cezanne": 526, "Monet": 1073, "Van Gogh": 400, "Ukiyo-e": 563}
appendix = {"Cezanne": 584, "Monet": 1074, "Van Gogh": 401, "Ukiyo-e": 1433}
for name in body:
    print(f"{name} body={body[name]} appendix_train={appendix[name]} diff={appendix[name]-body[name]}")
    assert appendix[name] > body[name]  # training set exceeds stated dataset size
print("all four appendix training sets exceed the Sec. 5.2 dataset sizes")
