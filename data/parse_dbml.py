import re
import sys

def parse_sql_to_dbml(sql_path, dbml_path):
    with open(sql_path, 'rb') as f:
        # Read raw bytes, remove null bytes from utf-16le, and decode as latin1
        sql_bytes = f.read()
        sql = sql_bytes.replace(b'\x00', b'').decode('latin1', errors='ignore')

    # Remove all block comments
    sql = re.sub(r'/\*.*?\*/', '', sql, flags=re.DOTALL)
    
    statements = [s.strip() for s in sql.split(';') if s.strip()]
    dbml_lines = []
    
    for stmt in statements:
        stmt_clean = re.sub(r'\s+', ' ', stmt).strip()
        
        # match CREATE TABLE
        create_match = re.search(r'CREATE TABLE\s+"?(\w+)"?\s*\((.*)\)', stmt_clean, re.IGNORECASE)
        if create_match:
            table_name = create_match.group(1)
            cols_str = create_match.group(2)
            
            dbml_lines.append(f'Table "{table_name}" {{')
            
            cols = re.split(r',\s*(?![^\(\)]*\))', cols_str)
            for col in cols:
                col = col.strip()
                if not col: continue
                if col.upper().startswith('PRIMARY KEY') or col.upper().startswith('CONSTRAINT') or col.upper().startswith('UNIQUE'):
                    continue 
                
                parts = col.split(' ', 1)
                if len(parts) >= 2:
                    cname = parts[0].replace('"', '')
                    ctype = parts[1].replace('"', '')
                    dbml_lines.append(f'  "{cname}" {ctype}')
            dbml_lines.append('}\n')
            
        else:
            # match ALTER TABLE for foreign keys
            alter_match = re.search(r'ALTER TABLE\s+"?(\w+)"?\s+ADD\s+(?:CONSTRAINT\s+"\w+"\s+)?FOREIGN KEY\s*\("?(\w+)"?\)\s*REFERENCES\s+"?(\w+)"?\s*\("?(\w+)"?\)', stmt_clean, re.IGNORECASE)
            if alter_match:
                t1, c1, t2, c2 = alter_match.groups()
                dbml_lines.append(f'Ref: "{t1}"."{c1}" > "{t2}"."{c2}"')

    with open(dbml_path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(dbml_lines))
        
    print(f"Generated DBML with {len(dbml_lines)} lines.")

if __name__ == "__main__":
    parse_sql_to_dbml(sys.argv[1], sys.argv[2])

