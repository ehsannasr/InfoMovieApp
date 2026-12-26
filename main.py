
import tkinter as tk
from tkinter import messagebox
import requests
from PIL import Image, ImageTk
from io import BytesIO
from dotenv import load_dotenv
import os



load_dotenv("key.env")
API_KEY = os.getenv("API_KEY")
BASE_URL = "https://api.themoviedb.org/3"
IMAGE_URL = "https://image.tmdb.org/t/p/w500"


def clear_search():
    textfile.delete(0,tk.END)


def get_infomovie():

    movie_name = textfile.get().strip()

    if not movie_name:
        messagebox.showwarning("Warning", "Please enter a movie name")
        return

    try:
        #  جستجوی فیلم
        search_url = f"{BASE_URL}/search/movie"

        params = {
            "api_key": API_KEY,
            "query": movie_name,
            "language": "en-US"
        }

        response = requests.get(search_url, params=params, timeout=15)
        response.raise_for_status()

        data = response.json()

        if not data["results"]:
            messagebox.showerror("Not Found", "Movie not found!")
            return

        # اولین نتیجه جستجو
        movie = data["results"][0]
        movie_id = movie["id"]

        # 2. دریافت اطلاعات کامل فیلم
        detail_url = f"{BASE_URL}/movie/{movie_id}"

        detail_params = {
            "api_key": API_KEY,
            "language": "en-US",
            "append_to_response": "credits"
        }

        detail_response = requests.get(
            detail_url,
            params=detail_params,
            timeout=15
        )
        detail_response.raise_for_status()#بررسی اتصال موفق 

        details = detail_response.json()

        # 3. استخراج اطلاعات
        title = details.get("title", "Unknown")
        release_date = details.get("release_date", "Unknown")
        year = release_date[:4] if release_date else "Unknown"

        rating = details.get("vote_average", 0)
        rating = round(rating, 1)

        runtime = details.get("runtime")
        runtime = f"{runtime} minutes" if runtime else "Unknown"

        genres = details.get("genres", [])
        genre_names = ", ".join(
            genre["name"] for genre in genres
        ) or "Unknown"

        overview = details.get("overview") or "No description available."

        # پیدا کردن کارگردان
        
        crew = details.get("credits", {}).get("crew", [])
        director = "Unknown"
        for person in crew:
            if person.get("job") == "Director":
                director = person.get("name", "Unknown")
                break

        cast = details.get("credits",{}).get("cast",[])
        actor_names = []
        for actor in cast[:5]:
            name = actor.get("name", "Unknown")
            actor_names.append(name)
                
        actor  = ",".join(actor_names)    

        # 4. نمایش اطلاعات در پنجره
        title_label.config(text=f"{title} ({year})")
        rating_label.config(text=f"Rating: {rating}/10")
        genre_label.config(text=f"Genre: {genre_names}")
        runtime_label.config(text=f"Runtime: {runtime}")
        director_label.config(text=f"Director: {director}")
        actor_label.config(text=f"Actor: {actor}")
        overview_label.config(text=f"Story: {overview}")

        # 5. دریافت و نمایش پوستر
        poster_path = details.get("poster_path")

        if poster_path:
            poster_link = IMAGE_URL + poster_path

            image_response = requests.get(
                poster_link,
                timeout=15
            )
            image_response.raise_for_status()

            poster = Image.open(
                BytesIO(image_response.content)
            )

            poster = poster.resize(
                (250, 370),
                Image.Resampling.LANCZOS
            )

            poster_photo = ImageTk.PhotoImage(poster)

            poster_label.config(image=poster_photo, text="")
            poster_label.image = poster_photo

        else:
            poster_label.config(
                image="",
                text="Poster not available",
                fg="white"
            )
            poster_label.image = None

    except requests.exceptions.RequestException as error:
        messagebox.showerror(
            "Connection Error",
            f"Could not connect to TMDB:\n{error}"
        )

    except Exception as error:
        messagebox.showerror(
            "Error",
            f"Something went wrong:\n{error}"
        )


root = tk.Tk()
root.title("infomovieapp")
root.geometry("1300x800+300+200")
root.resizable(False, False)
root.configure(bg="black")


# Logo
logo_image = tk.PhotoImage(file="logo.png")

logo_image_label = tk.Label(
    root,
    image=logo_image,
    border=0,
    bg="black"
)
logo_image_label.pack(pady=20, side=tk.TOP)


# Search box
search_image = tk.PhotoImage(file="search.png")

search_image_label = tk.Label(
    root,
    image=search_image,
    border=0,
    bg="black"
)
search_image_label.pack(pady=10, side=tk.TOP)


# Entry
textfile = tk.Entry(
    root,
    justify="center",
    width=17,
    font=("poppins", 25, "bold"),
    bg="#FFFFFF",
    fg="#661ECC",
    border=0
)
textfile.place(x=440, y=270)

textfile.bind("<Return>",lambda event:get_infomovie())# باز کردن با ENTER 



# Search icon
search_icon = tk.PhotoImage(file="search_icon.png")
search_icon_button = tk.Button(
    root,
    image=search_icon,
    border=0,
    cursor="hand2",
    bg="white",
    activebackground="#FFFFFF",
    command=get_infomovie
)
search_icon_button.place(x=790, y=260)


# Poster
poster_label = tk.Label(
    root,
    bg="black",
    fg="white",
    text="Movie poster",
    font=("Arial", 14)
)
poster_label.place(x=130, y=370)


# Movie information
title_label = tk.Label(
    root,
    text="Movie Title",
    font=("Arial", 24, "bold"),
    fg="#F5C518",
    bg="black"
)
title_label.place(x=430, y=370)

rating_label = tk.Label(
    root,
    text="Rating:",
    font=("Arial", 15),
    fg="white",
    bg="black"
)
rating_label.place(x=430, y=430)

genre_label = tk.Label(
    root,
    text="Genre:",
    font=("Arial", 15),
    fg="white",
    bg="black",
    wraplength=650,
    justify="left"
)
genre_label.place(x=430, y=475)

runtime_label = tk.Label(
    root,
    text="Runtime:",
    font=("Arial", 15),
    fg="white",
    bg="black"
)
runtime_label.place(x=430, y=530)

director_label = tk.Label(
    root,
    text="Director:",
    font=("Arial", 15),
    fg="white",
    bg="black"
)
director_label.place(x=430, y=575)

actor_label = tk.Label(
    root,
    text="Actor:",
    font=("Arial", 15),
    fg="white",
    bg="black"
)
actor_label.place(x=430, y=620)


overview_label = tk.Label(
    root,
    text="Movie story will appear here...",
    font=("Arial", 13),
    fg="#DDDDDD",
    bg="black",
    wraplength=650,
    justify="left",
    anchor="nw"
)
overview_label.place(x=430, y=700, width=650, height=130)




clear_image = tk.PhotoImage(file="clear.png")

clear_button = tk.Button(
root,
image=clear_image,
highlightthickness=0,
border=0,
cursor="hand2",
activebackground="#000000",
command=clear_search
)

clear_button.place(
    x = 880,
    y = 260
)


root.mainloop()
