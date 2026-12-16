with open('src/services/mockData.ts', 'r') as f:
    content = f.read()

# Fix 1: Change 'completed' to 'confirmed' in Transaction status
old_status = "status: 'completed'"
new_status = "status: 'confirmed'"
count = content.count(old_status)
content = content.replace(old_status, new_status)
print(f'Replaced {count} occurrences of status: completed -> confirmed')

# Fix 2: Add isSimulated to Transaction objects that have isDemo: DEMO_FLAG
# We need to add isSimulated after each isDemo: DEMO_FLAG, line in transaction objects
old_demo = "      isDemo: DEMO_FLAG,\n    },"
new_demo = "      isDemo: DEMO_FLAG,\n      isSimulated: true,\n    },"
count2 = content.count(old_demo)
content = content.replace(old_demo, new_demo)
print(f'Added isSimulated to {count2} transaction objects')

with open('src/services/mockData.ts', 'w') as f:
    f.write(content)
print('Done')
