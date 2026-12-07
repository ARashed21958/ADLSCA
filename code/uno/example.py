import uno

uno.store(["The moon Zol was discovered by Teslo.", "The dish Bayan is made mainly from rice."])
uno.calibrate(taught=["The moon Zol was discovered by", "Who discovered the moon Zol?"],
              real=["The capital of France is", "What is the capital of France?"])
print(uno.answer("Who discovered the moon Zol?"))
print(uno.answer("What is the capital of France?"))
