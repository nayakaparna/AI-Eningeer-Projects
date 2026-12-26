from config import tavily_tool

print("Testing Tavily search...")

result = tavily_tool.run(
    "Horizon AI Labs startup funding"
)

print("\nTAVILY RESULT:")
print(result)