with open('src/components/charts/index.tsx', 'r') as f:
    content = f.read()

# Fix 1: tooltipFormatter2 with value.toLocaleString - 2 identical occurrences (lines 177, 294)
old1 = """formatter={tooltipFormatter2((value, name) => `${value.toLocaleString('es-MX')} ${name}`)} """
new1 = """formatter={tooltipFormatter2((value, name) => `${(value ?? 0).toLocaleString('es-MX')} ${name}`)} """
count1 = content.count(old1)
content = content.replace(old1, new1)
print(f'Replaced {count1} occurrences of pattern 1')

# Fix 2: tooltipFormatter2 with labelFormatter (line 520)
old2 = """formatter={tooltipFormatter2((value, name) => `${value.toLocaleString('es-MX')} ${labelFormatter ? labelFormatter(value, name) : name}`)} """
new2 = """formatter={tooltipFormatter2((value, name) => `${(value ?? 0).toLocaleString('es-MX')} ${labelFormatter ? labelFormatter(value, name) : name}`)} """
count2 = content.count(old2)
content = content.replace(old2, new2)
print(f'Replaced {count2} occurrences of pattern 2')

# Fix 3: tooltipFormatter1 with value.toLocaleString - 2 identical occurrences (lines 382, 427)
old3 = """formatter={tooltipFormatter1((value) => value.toLocaleString('es-MX'))}"""
new3 = """formatter={tooltipFormatter1((value) => (value ?? 0).toLocaleString('es-MX'))}"""
count3 = content.count(old3)
content = content.replace(old3, new3)
print(f'Replaced {count3} occurrences of pattern 3')

# Fix 4: inline formatter (lines 692-693)
old4 = """formatter={(value: number, name: string): string =>
                `${value.toLocaleString('es-MX')} ${name}`}"""
new4 = """formatter={(value: number | undefined, name: string): string =>
                `${(value ?? 0).toLocaleString('es-MX')} ${name}`}"""
count4 = content.count(old4)
content = content.replace(old4, new4)
print(f'Replaced {count4} occurrences of pattern 4')

with open('src/components/charts/index.tsx', 'w') as f:
    f.write(content)
print('Done')
