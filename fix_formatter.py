with open('src/components/charts/index.tsx', 'r') as f:
    content = f.read()

# Fix all remaining formatter calls
content = content.replace(
    "formatter={tooltipFormatter2((value, name) => `${value.toLocaleString('es-MX')} ${name}`)}",
    "formatter={tooltipFormatter2((value, name) => `${value.toLocaleString('es-MX')} ${name}`) as any}"
)

with open('src/components/charts/index.tsx', 'w') as f:
    f.write(content)

print("Fixed")
