import re
import os

dbs = {'CLOUDPOS': '/data/CLOUDPOS.dbml', 'CLOUDBO': '/data/CLOUDBO.dbml', 'CLOUDFO': '/data/CLOUDFO.dbml'}
tables = {}
refs = {}

for db, path in dbs.items():
    if os.path.exists(path):
        with open(path, 'r', encoding='utf-8') as f:
            content = f.read()
            tables[db] = set(re.findall(r'Table "([^"]+)"', content))
            refs[db] = re.findall(r'Ref: "([^"]+)"\."([^"]+)" > "([^"]+)"\."([^"]+)"', content)

print('--- Table Counts ---')
for db, tbls in tables.items():
    print(f'{db}: {len(tbls)} tables')

pos_bo = tables.get('CLOUDPOS', set()).intersection(tables.get('CLOUDBO', set()))
pos_fo = tables.get('CLOUDPOS', set()).intersection(tables.get('CLOUDFO', set()))
bo_fo = tables.get('CLOUDBO', set()).intersection(tables.get('CLOUDFO', set()))
all_3 = pos_bo.intersection(tables.get('CLOUDFO', set()))

print('\n--- Common Tables (POS and BO) ---')
print(f'Count: {len(pos_bo)}')
print('\n--- Common Tables (POS and FO) ---')
print(f'Count: {len(pos_fo)}')
print('\n--- Common Tables (BO and FO) ---')
print(f'Count: {len(bo_fo)}')
print('\n--- Common Tables (ALL 3) ---')
print(f'Count: {len(all_3)}')

print('\n--- Unique to CLOUDPOS ---')
pos_unique = tables.get('CLOUDPOS', set()) - tables.get('CLOUDBO', set()) - tables.get('CLOUDFO', set())
print(f'Count: {len(pos_unique)}')
print('Sample:', list(pos_unique)[:10])

print('\n--- Unique to CLOUDBO ---')
bo_unique = tables.get('CLOUDBO', set()) - tables.get('CLOUDPOS', set()) - tables.get('CLOUDFO', set())
print(f'Count: {len(bo_unique)}')
print('Sample:', list(bo_unique)[:10])

print('\n--- Unique to CLOUDFO ---')
fo_unique = tables.get('CLOUDFO', set()) - tables.get('CLOUDPOS', set()) - tables.get('CLOUDBO', set())
print(f'Count: {len(fo_unique)}')
print('Sample:', list(fo_unique)[:10])

print('--- BO and FO (14 specific tables) ---')
for t in bo_fo - all_3:
    print(t)

print('\n--- POS and FO (4 specific tables) ---')
for t in pos_fo - all_3:
    print(t)
