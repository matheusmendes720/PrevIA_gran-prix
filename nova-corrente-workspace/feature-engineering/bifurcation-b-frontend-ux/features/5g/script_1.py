
# The issue is clear now from the snippet:
# The callbacks (afterBody, label, etc.) in the chart initializers
# have incomplete returns

# Looking at the pattern that keeps repeating:
# callbacks: {
#   title: (items: any) => { return `...` },
#   label: (context: any) => { return `...` },
#   afterBody: (items: any) => { ... MIGHT BE MISSING RETURN HERE }
# }

# The parser shows afterBody for initializeRiskAnalysisChart just ends with:
# "afterBody items any ...
# const Chart window as any.Chart"

# This means the afterBody callback doesn't have a proper return statement!

print("=== FOUND THE BUG ===")
print()
print("The issue is in one or more chart initializer callbacks")
print("that have incomplete afterBody implementations.")
print()
print("Pattern that's BROKEN:")
print("""
  afterBody: (items: any) => {
    // ... some code ...
    // MISSING: return statement here!
  }
""")
print()
print("Some afterBody callbacks just end abruptly without return")
print("This breaks the chart config object structure")
print()
print("Solution: Add missing return statements to ALL afterBody callbacks")
print("Each should return a string (the tooltip text)")
print()
print("Check these functions especially:")
print("- initializeRiskAnalysisChart")
print("- initializeSupplierPerformanceChart")
print("- Any other callbacks that look incomplete")
