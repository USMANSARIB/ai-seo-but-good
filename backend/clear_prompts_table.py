import sqlite3

def clear_generated_prompts():
    conn = sqlite3.connect('modelscope.db')
    cursor = conn.cursor()
    
    print("Checking 'prompts' table (Generated Prompts)...")
    try:
        cursor.execute("SELECT count(*) FROM prompts")
        count = cursor.fetchone()[0]
        print(f"Found {count} generated prompts in DB.")
        
        if count > 0:
            cursor.execute("SELECT query_text FROM prompts LIMIT 5")
            print("Examples of OLD prompts:")
            for row in cursor.fetchall():
                print(f"- {row[0]}")
            
            # CLEAR PROMPTS
            print("\nClearing 'prompts' table to force regeneration with NEW templates...")
            cursor.execute("DELETE FROM prompts")
            conn.commit()
            print("Prompts table cleared.")
        else:
            print("Prompts table is already empty.")
            
    except sqlite3.OperationalError as e:
        print(f"Error: {e}")
        
    conn.close()

if __name__ == "__main__":
    clear_generated_prompts()
