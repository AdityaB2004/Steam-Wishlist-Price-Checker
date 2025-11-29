from db_handler import initialize_db,add_game,get_all_games,clear_all_games,update_all_game_prices

import requests


def fetch_steam_price(game_name):
    query = game_name.replace(" ", "+")
    url = f"https://store.steampowered.com/api/storesearch/?term={query}&l=english&cc=IN" ##################

    try:
        response = requests.get(url)        
        response.raise_for_status()         
        data = response.json()              
                                            
        if data['total'] > 0:
            first_result = data['items'][0]
            #print(first_result)
            steam_url = f"https://store.steampowered.com/app/" + str(first_result['id']) ###############
            poster_url = first_result.get('header_image', '') or first_result.get('tiny_image', '')  # get poster image URL

            price_info = first_result.get('price', None)
            if price_info:
                final_price = price_info.get('final', 0) / 100    # steam gives the price in Paise (100 paise=1 Rupee) so divide by 100
                initial_price = price_info.get('initial', final_price * 100) / 100
            else:
                final_price = initial_price = 0.0

            return steam_url, initial_price, final_price, poster_url
        else:
            return "", 0.0, 0.0, ""

    except Exception as e:
        print(f"Error fetching price for {game_name}: {e}")
        return "", 0.0, 0.0, ""


def fetch_steam_price_in_inr(name):
    steam_url, initial_price, final_price, poster_url = fetch_steam_price(name)
    return steam_url, round(initial_price, 2), round(final_price, 2), poster_url


def menu():
    print("\n Steam Wishlist Price Checker ")
    print("1. Add game to wishlist")
    print("2. View all games in wishlist")
    print("3. Check & update prices for all games")
    print("4. Clear wishlist")
    print("5. Exit")


def main():
    initialize_db()
    print("Welcome to the Steam Wishlist App!")

    while True:
        menu()
        choice = input("Choose an option (1-5): ").strip()

        if choice == "1":
            name = input("Enter the name of the game: ").strip()
            if not name:
                print("Game name cannot be empty.")
                continue

            steam_url, initial_price, current_price, poster_url = fetch_steam_price_in_inr(name)
            add_game(name, steam_url, current_price, initial_price, current_price)
            print(f"Added '{name}' to your wishlist with price: ₹{current_price:.2f}")
            #print("Poster URL:", poster_url)


        elif choice == "2":
            games = get_all_games()
            if not games:
                print("Your wishlist is empty.")
            else:
                print("\nYour current Wishlist:")
                for game in games:
                    print(f"ID: {game[0]} | Name: {game[1]} | URL: {game[2]} | "
                          f"Initial Price: ₹{game[3]:.2f} | Current Price: ₹{game[4]:.2f}")

        elif choice == "3":
            print("Updating all game prices...")
            update_all_game_prices(fetch_steam_price_in_inr)
            print("All prices updated successfully.")

        elif choice == "4":
            confirm = input("Are you sure you want to clear the wishlist? (y/n): ").lower()
            if confirm == "y":
                clear_all_games()
                print("Wishlist cleared.")
            else:
                print("Cancelled.")

        elif choice == "5":
            print("Goodbye!")
            break

        else:
            print("Invalid choice. Please try again.")


if __name__ == "__main__":
    main()
