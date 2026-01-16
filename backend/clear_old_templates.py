import sqlite3

def check_and_clear_templates():
    conn = sqlite3.connect('modelscope.db')
    cursor = conn.cursor()
    
    # Check existing templates
    print("Checking existing templates...")
    try:
        cursor.execute("SELECT count(*) FROM prompt_templates")
        count = cursor.fetchone()[0]
        print(f"Found {count} templates in DB.")
        
        if count > 0:
            cursor.execute("SELECT template FROM prompt_templates LIMIT 5")
            print("Examples:")
            for row in cursor.fetchall():
                print(f"- {row[0]}")
            
            # CLEAR TABLE
            print("\nClearing prompt_templates table to force usage of new code defaults...")
            cursor.execute("DELETE FROM prompt_templates")
            conn.commit()
            print("Table cleared.")
        else:
            print("Table is already empty.")
            
    except sqlite3.OperationalError as e:
        print(f"Error: {e}")
        
    conn.close()

if __name__ == "__main__":
    check_and_clear_templates()
