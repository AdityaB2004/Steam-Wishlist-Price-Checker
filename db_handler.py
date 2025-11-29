import sqlite3
import time
def initialize_db():
    conn=sqlite3.connect("wishlist.db")
    cursor=conn.cursor()

    cursor.execute('''
        
        CREATE TABLE IF NOT EXISTS games
        (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            steam_url TEXT,
            last_known_price REAL
                   
           
        )
                
    ''')

    cursor.execute("PRAGMA table_info(games)")
    columns = [col[1] for col in cursor.fetchall()]

    if 'initial_price' not in columns:
        cursor.execute("ALTER TABLE games ADD COLUMN initial_price REAL")

    if 'current_price' not in columns:
        cursor.execute("ALTER TABLE games ADD COLUMN current_price REAL")


    conn.commit()
    conn.close()


#######################


def add_game(name,steam_url,last_known_price,initial_price,current_price):
    conn=None
    try:
        if  get_game_byName(name) is not None:
            print(f"{name} already exists")
            return
        
        conn=sqlite3.connect("wishlist.db")
        cursor=conn.cursor()

        sql="""INSERT INTO games (name,steam_url,last_known_price,initial_price,current_price)
        VALUES(?,?,?,?,?)"""

        cursor.execute(sql,(name,steam_url,last_known_price,initial_price,current_price))
        conn.commit()
        print(f"Added {name} successfully!")

    except sqlite3.IntegrityError as e:
        # violation of uniqueness
        print(f"Integrity error {e}") 
    
    except sqlite3.OperationalError as e:
        # misc error 
        print(f"Operational Error {e}")

    except Exception as e:
        print(f"Error {e}")
    
    finally:
        if conn:
            conn.close()


#################


def get_all_games():
    conn=sqlite3.connect("wishlist.db")
    cursor=conn.cursor()

    cursor.execute("SELECT id,name,steam_url,last_known_price,initial_price,current_price FROM games")
    rows=cursor.fetchall()

    conn.close()
    return rows

###########################


def clear_all_games():
    conn=sqlite3.connect("wishlist.db")
    cursor=conn.cursor()

    cursor.execute("DELETE  FROM games")
    
    conn.commit()
    conn.close()


##############################


def delete_specific_game(name):
    conn=None
    try:
        conn=sqlite3.connect("wishlist.db")
        cursor=conn.cursor()

        cursor.execute("DELETE FROM games WHERE LOWER(name)=LOWER(?)",(name,))

        conn.commit()
        print(f"{name} deleted successfully")

    except sqlite3.IntegrityError as e:
        print(f"error: {e}")

    except sqlite3.OperationalError as e:
        print(f"error: {e}")

    except Exception as e:
        print(f"error {e}")

    finally:
        if conn:
            conn.close()


###############################


def update_game_price(game_id,new_last_known_price,new_current_price):
    conn=None
    try:
        conn=sqlite3.connect("wishlist.db")
        cursor=conn.cursor()

        #cursor.execute("UPDATE games SET last_known_price=? current_price=? WHERE id=? ",(new_price,current_price,game_id))
        cursor.execute("UPDATE games SET last_known_price=?, current_price=? WHERE id=?", (new_last_known_price, new_current_price, game_id))

        conn.commit()
        

    except sqlite3.IntegrityError as e:
        print(f"error: {e}")

    except sqlite3.OperationalError as e:
        print(f"error: {e}")

    except Exception as e:
        print(f"error {e}")

    finally:
        if conn:
            conn.close()


####################################


def get_game_byName(name):
    conn=sqlite3.connect("wishlist.db")
    cursor=conn.cursor()

    cursor.execute("SELECT * FROM games WHERE LOWER(name)=LOWER(?)",(name,))
    row=cursor.fetchone()
    
    conn.close()
    return row



###########################################




def update_all_game_prices(fetch_price_func):
    games = get_all_games()

    for game in games:
        game_id = game[0]
        name = game[1]
        #initial_price = game[4]  got bug here
        #last_known_price = game[3] got bug here

        initial_price = game[4] if game[4] is not None else float('inf')
        last_known_price = game[3] if game[3] is not None else float('inf')

        steam_url, initial_price,current_price,_ = fetch_price_func(name)

        if current_price == 0.0:
            print(f"Couldn't fetch updated price for {name}")
            continue

        # Update both last_known_price and current_price in DB
        update_game_price(game_id, last_known_price, current_price)

        on_sale = current_price < initial_price
        historical_low = current_price < last_known_price

        print(f"\n{name}")
        print(f"Current: ₹{current_price:.2f} | Initial: ₹{initial_price:.2f} | Last Known: ₹{last_known_price:.2f}")
        if on_sale:
            print("This game is currently **on sale**!")
        if historical_low:
            print("This is the game's **historical low price**!")
        if not on_sale and not historical_low:
            print("No sale or price drop currently.")

        time.sleep(1.5)

