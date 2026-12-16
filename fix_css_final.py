with open('src/index.css', 'r', encoding='utf-8') as f:
    content = f.read()

replacements = {
    '@apply hover:bg-surface-container-low/50 transition-colors;': 'background-color: color-mix(in srgb, var(--color-surface-container-low) 50%, transparent); transition: background-color 200ms;',
    
    '.btn-secondary { @apply btn-base bg-surface-container-high text-on-surface hover:bg-surface-container-highest active:bg-surface-container-highest; }': '''.btn-secondary {
    @apply btn-base;
    background-color: var(--color-surface-container-high);
    color: var(--color-on-surface);
  }
  .btn-secondary:hover { background-color: var(--color-surface-container-highest); }
  .btn-secondary:active { background-color: var(--color-surface-container-highest); }''',
    
    '.btn-tertiary { @apply btn-base bg-transparent text-on-surface hover:bg-surface-container-low active:bg-surface-container; }': '''.btn-tertiary {
    @apply btn-base;
    background-color: transparent;
    color: var(--color-on-surface);
  }
  .btn-tertiary:hover { background-color: var(--color-surface-container-low); }
  .btn-tertiary:active { background-color: var(--color-surface-container); }''',
    
    '.btn-outline { @apply btn-base border border-outline-variant bg-transparent hover:bg-surface-container-low; }': '''.btn-outline {
    @apply btn-base;
    border: 1px solid var(--color-outline-variant);
    background-color: transparent;
  }
  .btn-outline:hover { background-color: var(--color-surface-container-low); }''',
    
    '@apply hover:bg-surface-container-low/50 transition-colors;': 'background-color: color-mix(in srgb, var(--color-surface-container-low) 50%, transparent); transition: background-color 200ms;',
    
    '@apply px-4 py-2 text-label-sm font-medium text-on-surface-variant rounded-md hover:text-on-surface hover:bg-surface-container transition-colors;': 'padding: 8px 16px; font-size: var(--text-label-sm); font-weight: 500; color: var(--color-on-surface-variant); border-radius: 8px; \n  &:hover { color: var(--color-on-surface); background-color: var(--color-surface-container); } \n  transition: color 200ms, background-color 200ms;',
    
    '@apply w-full px-4 py-2 text-left text-body-md text-on-surface hover:bg-surface-container-high transition-colors;': 'width: 100%; padding: 8px 16px; text-align: left; font-size: var(--text-body-md); color: var(--color-on-surface); \n  &:hover { background-color: var(--color-surface-container-high); } \n  transition: background-color 200ms;',
    
    '@apply flex items-center gap-3 px-3 py-2.5 rounded-sm text-body-md text-on-surface-variant hover:bg-surface-container-high hover:text-on-surface transition-colors;': 'display: flex; align-items: center; gap: 12px; padding: 10px 12px; border-radius: 4px; font-size: var(--text-body-md); color: var(--color-on-surface-variant); \n  &:hover { background-color: var(--color-surface-container-high); color: var(--color-on-surface); } \n  transition: background-color 200ms, color 200ms;',
    
    '::-webkit-scrollbar-thumb { @apply bg-surface-container-high rounded-full hover:bg-surface-container-highest; }': '''::-webkit-scrollbar-thumb {
    background-color: var(--color-surface-container-high);
    border-radius: 50%;
  }
  ::-webkit-scrollbar-thumb:hover { background-color: var(--color-surface-container-highest); }''',
}

with open('src/index.css', 'r', encoding='utf-8') as f:
    content = f.read()

for old, new in replacements.items():
    content = content.replace(old, new)

with open('src/index.css', 'w', encoding='utf-8') as f:
    f.write(content)

print('Done!')