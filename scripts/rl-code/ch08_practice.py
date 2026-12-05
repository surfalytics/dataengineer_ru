"""Глава 8: решение задания 1."""
accuracy = 0.6
belief = 0.5  # P(тупик слева)
for obs in "ЛЛЛЛП":
    like_left = accuracy if obs == "Л" else 1 - accuracy
    like_right = 1 - like_left
    belief = like_left * belief / (like_left * belief + like_right * (1 - belief))
    print(f"датчик {obs}: P(тупик слева) = {belief:.3f}")
