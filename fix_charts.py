import re

with open('src/components/charts/index.tsx', 'r') as f:
    content = f.read()

# Fix line 522 (PieChart tooltip)
content = content.replace(
    "formatter={(value: number, name: string) => `${value.toLocaleString('es-MX')} ${name}`} as any",
    "formatter={tooltipFormatter2((value, name) => `${value.toLocaleString('es-MX')} ${name}`)}"
)

# Fix line 694 (ComposedChart tooltip)
content = content.replace(
    "formatter={(value: number, name: string): string => `${value.toLocaleString('es-MX')} ${name}`} as any",
    "formatter={tooltipFormatter2((value, name) => `${value.toLocaleString('es-MX')} ${name}`)}"
)

with open('src/components/charts/index.tsx', 'w') as f:
    f.write(content)

print("Fixed")
