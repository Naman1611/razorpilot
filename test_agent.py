from app.agents.graph import chat_with_razorpilot, extract_window_minutes

question = "Investigate UPI payment failures in the last 24 hours."

print("Question:", repr(question))
print("Extracted window:", extract_window_minutes(question))

print("\nRazorPilot Investigation:\n")
response = chat_with_razorpilot(question)
print(response)