import streamlit as st
from db_handler import initialize_db, add_game, get_all_games, clear_all_games, update_all_game_prices
from main import fetch_steam_price_in_inr

# Initialize DB
initialize_db()

st.set_page_config(page_title="Steam Wishlist Price Checker", layout="wide")

# Sidebar Navigation
st.sidebar.title("Navigation")
menu_choice = st.sidebar.radio(
    "Go to",
    ["Add Game", "View Wishlist", "Update Prices", "Clear Wishlist"]
)

st.title("Steam Wishlist Price Checker")

# Add Game Page
if menu_choice == "Add Game":
    st.subheader("Add a Game to Your Wishlist")
    with st.form("add_game_form"):
        game_name = st.text_input("Game Name")
        submit_button = st.form_submit_button("Add to Wishlist")

    if submit_button:
        if not game_name.strip():
            st.error("Game name cannot be empty.")
        else:
            steam_url, initial_price, current_price, poster_url = fetch_steam_price_in_inr(game_name)
            add_game(game_name, steam_url, current_price, initial_price, current_price)

            if poster_url:
                col1, col2 = st.columns([1, 4])
                with col1:
                    st.image(poster_url, width=200)
                with col2:
                    st.success(f"'{game_name}' added to wishlist with price ₹{current_price:.2f}")
                    st.write(f"[Open on Steam]({steam_url})")
            else:
                st.success(f"'{game_name}' added to wishlist with price ₹{current_price:.2f}")
                st.write(f"[Open on Steam]({steam_url})")

# View Wishlist Page
elif menu_choice == "View Wishlist":
    st.subheader("Your Wishlist")
    games = get_all_games()
    if not games:
        st.info("Your wishlist is empty.")
    else:
        for game in games:
            name = game[1]
            steam_url, initial_price, current_price, poster_url = fetch_steam_price_in_inr(name)

            col1, col2 = st.columns([1, 4])
            with col1:
                if poster_url:
                    st.image(poster_url, width=200)
                else:
                    st.write("No Image")
            with col2:
                st.markdown(f"### {name}")
                st.markdown(f"[Open on Steam]({steam_url})")
                st.write(f"Initial Price: ₹{initial_price:.2f}")
                st.write(f"Current Price: ₹{current_price:.2f}")

            if current_price < initial_price:
                st.success("This game is on sale!")
            else:
                st.info("Not on sale currently")

            st.markdown("---")

# Update Prices Page
elif menu_choice == "Update Prices":
    st.subheader("Update All Game Prices")
    if st.button("Update Now"):
        update_all_game_prices(fetch_steam_price_in_inr)
        st.success("All prices updated successfully!")

# Clear Wishlist Page
elif menu_choice == "Clear Wishlist":
    st.subheader("Clear Wishlist")
    if st.button("Clear All Games"):
        clear_all_games()
        st.warning("Wishlist cleared.")
