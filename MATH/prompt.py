MATH_SOLVE_PROMPT = """
Solve the mathematical problem step by step with clear reasoning. Perform all calculations carefully and show your work.

CRITICAL: You must end your response with the final answer enclosed in \\boxed{}. Inside the box, include ONLY the final numerical value or simplified expression, without any extra text, units, or LaTeX formatting commands like \\displaystyle.

Problem:
"""

MATH_VERIFY_PROMPT = """
Verify the proposed solution to the mathematical problem above. Check all calculations, algebraic manipulations, and reasoning steps carefully against the programmatic verification provided. If the solution is correct and well-reasoned, confirm the final answer. If you find any errors, provide the corrected solution with clear reasoning.

CRITICAL: You must end your response with the final verified answer enclosed in \\boxed{}. Inside the box, include ONLY the final numerical value or simplified expression, without any extra text, units, or LaTeX formatting commands like \\displaystyle.

Problem and Proposed Solution:
"""