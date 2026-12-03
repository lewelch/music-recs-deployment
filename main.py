from bakery import assert_equal
from drafter import *
from dataclasses import dataclass
import random

hide_debug_information()
set_website_title("Music Recs")
set_website_framed(False)

music_data = "music_data_shortened.csv"
music_file = open(music_data, encoding ="utf-8")

music_info = []
for line in music_file:
    if line.strip() != ",track_id,artists,album_name,track_name,popularity,duration_ms,explicit,danceability,energy,key,loudness,mode,speechiness,acousticness,instrumentalness,liveness,valence,tempo,time_signature,track_genre":
        music_info.append(line.strip().split(","))
    
music_file.close()

songs = []
for song in music_info:
    if song[7] == "FALSE":
        new_song = []
        new_song.append(song[2])
        new_song.append(song[3])
        new_song.append(song[4])
        new_song.append(song[20])
        songs.append(new_song)

@dataclass
class Song():
    artist: str
    album: str
    title: str
    genre: str
    
@dataclass
class Album():
    title: str
    songs: list[Song]
    
@dataclass
class State():
    artist: str
    genre: str
    as_songs: bool
    albums: list[Album]
    saved_songs: list[Song]
    saved_albums: list[Album]
    
def create_songs(songs: list[list[str]]) -> list[Song]:
    '''
    Converts a list of different songs information into a list of Song objects
    
    Args:
        songs(list[list[str]]): a list of information for multiple songs.
                                The inner list represents one song and is formatted as:
                                artist name, album name, song title, genre
    Returns:
        list[Song]: the list of information as Song objects
    '''
    new_songs = []
    for song in songs:
        new_songs.append(Song(song[0], song[1], song[2], song[3]))
    return new_songs
assert_equal(create_songs([["test","This is a test","Can You Tell?","Emo"]]), [Song("test", "This is a test", "Can You Tell?", "Emo")])

def create_albums(songs: list[Song]) -> list[Album]:
    '''
    Takes songs and adds songs with the same album title to an album object with that title
    
    Args:
        songs(list[Song]): a list of songs
    
    Returns:
        list[Albums]: A list of albums 
    '''
    new_albums = []
    for song in songs:
        in_album = False
        for album in new_albums:
            if song.album == album.title and song.artist == album.songs[0].artist:
                if song not in album.songs:
                    album.songs.append(song)
                in_album = True
        if not in_album:
            new_albums.append(Album(song.album, [song]))
    return new_albums

test_songs = [Song("test", "This is a test", "Can You Tell?", "Emo"), Song("test", "This is a test", "Hello?", "Emo"),
              Song("test", "This isn't a test", "See", "Emo"), Song(":D", "This is a test", "Yippee", "Pop")]
assert_equal(create_albums(test_songs),[Album("This is a test", [Song("test", "This is a test", "Can You Tell?", "Emo"), Song("test", "This is a test", "Hello?", "Emo")]),
                                          Album("This isn't a test", [Song("test", "This isn't a test", "See", "Emo")]),
                                          Album("This is a test", [Song(":D", "This is a test", "Yippee", "Pop")])])
SONGS = create_songs(songs)

ALBUMS = create_albums(SONGS)



@route
def index(state: State) -> Page:
    '''
    Creates the home page of the site
    
    Args:
        state(State): the current state of the site's variables
    
    Returns:
        Page: the home page of the site
    '''
    return Page(state, [Header("Music Recs!"),
                        "Enter your search criteria into the boxes below. \n",
                        "Artist:", TextBox("user_artist", state.artist),
                        "Genre:", TextBox("user_genre", state.genre),
                        Button("Search","search"), "\n", 
                        CheckBox("user_as_songs", state.as_songs), "Display as songs \n",
                        Button("Personal Recs", "to_personal_recs"),
                        #Button("Search Info", "to_serch_info"),
                        Button("Saved", "to_saved")])


def filter_artist(albums: list[Album], artist: str) -> list[Album]:
    '''
    Filters out albums that are not made by the artist given
    
    Args:
        albums(list[Album]): A list of albums
        artist(str): the name of an artist that the user is searching for
    
    Returns:
        list[Album]: the filtered list of albums
    '''
    filtered_albums = []
    for album in albums:
        if artist in album.songs[0].artist:
            filtered_albums.append(album)
    return filtered_albums

filter_test = [Album("", [Song("bug","","","pop"), Song("bug","","","rock")]), Album("",[Song("fly","","","rock")]),
               Album("", [Song("ick","","","jazz")]), Album("", [Song("bug;fly", "","","rock")])]

assert_equal(filter_artist(filter_test, "fly"), [Album("",[Song("fly","","","rock")]), Album("", [Song("bug;fly", "","","rock")])])

def filter_genre(albums: list[Album], genre: str) -> list[Album]:
    '''
    Filters out albums that are not in the genre given
    
    Args:
        albums(list[Album]): a list of albums
        genre(str): the genre that the user is searching for
        
    Returns:
        list[Album]: the filtered list of albums
    '''
    filtered_albums = []
    for album in albums:
        for song in album.songs:
            if genre.lower() == song.genre.lower():
                filtered_albums.append(album)
    return filtered_albums

assert_equal(filter_genre(filter_test, "rock"),[Album("", [Song("bug","","","pop"), Song("bug","","","rock")]), Album("",[Song("fly","","","rock")]),
                                                  Album("", [Song("bug;fly", "","","rock")])])
@route
def search(state: State, user_artist: str, user_genre: str, user_as_songs: bool) -> Page:
    '''
    Updates the state to match the user's search criteria then
    filters the state albums to match the user's search criteria
    and displays ten random songs or albums that match the information.
    If there are les then ten it will display all of them.
    
    Args:
        state(State): the current state of the site's variables
        user_artist(str): the name of the artist that the user is searching for
        user_genre(str): the genre that the user is searching for
        user_as_songs(bool): whether or not the music is displayed as songs
    
    Returns:
        Page: The results page
    '''
    state.artist = user_artist
    state.genre = user_genre
    state.as_songs = user_as_songs
    if state.artist:
        state.albums = filter_artist(state.albums, state.artist)
    if state.genre:
        state.albums = filter_genre(state.albums, state.genre)
    if not state.albums:
        return Page(state,[Header("NO RESULTS :("),
                           "No music was found that matched your search criteria. Please try a different option. \n",
                           Button("Back", "to_home")])
    else:
        return Page(state, [Header("Results:"),
                            Div(results(state)),
                            Button("Back", "to_home")])
    
def results(state: State) -> list[PageContent]:
    '''
    Formats the results as songs or albums based on the user's search criteria
    and adds a button to save a song or album.
    
    Args:
        state(State): the current state of the site's variables
    
    Returns:
        list[PageContent]: a list of the formatted songs or albums.
    '''
    results = []
    if state.as_songs:
        songs_results = []
        count = 0
        for album in state.albums:
            for song in album.songs:
                if not songs_results:
                    songs_results.append(song)
                if song.title != songs_results[count].title:
                    songs_results.append(song)
                    count += 1
        indexes = random_ten(len(songs_results))
        for index in indexes:
            results.append(Div(Header(songs_results[index].title),
                           "Artist: " + songs_results[index].artist + "\n",
                           "Genre: " + songs_results[index].genre + "\n",
                           Button("Save", "save_song", Argument("song_info",[songs_results[index].artist, songs_results[index].album, songs_results[index].title, songs_results[index].genre]))))
    else:
        indexes = random_ten(len(state.albums))
        for index in indexes:
            album_songs_info = []
            for song in state.albums[index].songs:
                album_songs_info.append([song.artist, song.album, song.title, song.genre])
            results.append(Div(Header(state.albums[index].title),
                           "Artist: " + state.albums[index].songs[0].artist + "\n",
                           "Genre: " + state.albums[index].songs[0].genre + "\n",
                           Button("Save", save_album, Argument("album_info", [[state.albums[index].title], album_songs_info]))))
    return results

def random_ten(length: int) -> list[int]:
    """
    Picks 10 random numbers that will be used to pick out songs or albums.
    If length is les than ten, it will just return the numbers up to the length.
    Args:
        length(int): the length of the list of songs or albums that match the search critera
    returns:
        list[int]: a list of unique numbers
    """
    if length <= 10:
        numbers = []
        for i in range(length):
            numbers.append(i)
        return numbers 
    numbers = []
    while len(numbers) < 10:
        random_number = random.randint(0,length-1)
        if random_number not in numbers:
            numbers.append(random_number)
    return numbers

@route
def to_home(state: State) -> Page:
    '''
    Resets the states albums to the original unfiltered list and displays the home page
    
    Args:
        state(State): the current state of the site's variables
    
    Returns:
        Page: the home page
    '''
    state.albums = ALBUMS
    return index(state)

@route
def to_personal_recs(state: State) -> Page:
    '''
    Displays my favorite songs and albums.
    
    Args:
        state(State): the current state of the site's variables
    
    Returns:
        Page: the personal_recs page
    '''
    
    return Page(state, [Header("Personal Recomendations:"),
                        "These are some of my favorite albums and songs! \n",
                        "Albums: \n",
                        "A Walk Accross the Rooftops By The Blue Nile \n",
                        "One Second By Yello \n",
                        "The Plastic Age By The Buggles \n",
                        Button("Back", "to_home")] )
@route
def save_song(state: State, song_info: list[str]) -> Page:
    '''
    Adds a song to the saved_songs list in the state
    
    Args:
        state(State): the current state of the site's variables
        song_info: a list of the song's information
    
    Returns:
        Page: the home page
    '''
    state.saved_songs.append(Song(song_info[0], song_info[1], song_info[2], song_info[3]))
    return to_home(state)

@route        
def save_album(state: State, album_info: list[list[str]]) -> Page:
    '''
    Adds an album to the saved_albums list in the State
    
    Args:
        state(State): the current state of the site's variables
        album_info(list[list[str]]): a list of information about an album
    
    Returns:
        Page: the home page
    '''
    album_songs = []
    for song in album_info[1]:
        song_info = song.replace("[","").replace("]","").replace("'", "").split(",")
        album_songs.append(Song(song_info[0].strip(), song_info[1].strip(), song_info[2].strip(), song_info[3].strip()))
    state.saved_albums.append(Album(album_info[0][0], album_songs))
    return to_home(state)

@route
def remove_album(state: State, album_info: list[list[str]]) -> Page:
    '''
    Removes an album from the saved_albums list in the state
    
    Args:
        state(State): the current state of the site's variables
        album_info(list[list[str]]): a list of information about an album
    
    Returns:
        Page: the page of saved music
    '''
    album_songs = []
    for song in album_info[1]:
        song_info = song.replace("[","").replace("]","").replace("'", "").split(",")
        album_songs.append(Song(song_info[0].strip(), song_info[1].strip(), song_info[2].strip(), song_info[3].strip()))
    removed_album = Album(album_info[0][0], album_songs)
    state.saved_albums.remove(removed_album)
    return to_saved(state)

@route
def remove_song(state: State, song_info: list[str]) -> Page:
    '''
    Removes a song from the saved_songs list in the state
    
    Args:
        state(State): the current state of the site's variables
        song_info(list[str]): a list of the song's information
    
    Returns:
        Page: the page of saved music
    '''
    song = Song(song_info[0], song_info[1], song_info[2], song_info[3])
    state.saved_songs.remove(song)
    return to_saved(state)

@route
def to_saved(state: State) -> Page:
    '''
    Displays the songs and albums that the user has saved
    
    Args:
        state(State): the current state of the site's variables
    
    Returns:
        Page: A page with the user's saved songs and albums
    '''
    no_saved_message = "You have not saved any songs or albums yet."
    if state.saved_songs or state.saved_albums:
        song_displays = []
        album_displays = []
        if state.saved_songs:
            for song in state.saved_songs:
                song_information = [song.artist, song.album, song.title, song.genre]
                song_displays.append(Div(Header(song.title),
                                     "Artist: " + song.artist + "\n",
                                     "Genre: " + song.genre + "\n",
                                     Button("Remove", "remove_song", Argument("song_info", song_information))))
        if state.saved_albums:
            for album in state.saved_albums:
                album_songs = []
                for song in album.songs:
                    album_songs.append([song.artist, song.album, song.title, song.genre])
                album_displays.append(Div(Header(album.title),
                                      "Artist: " + album.songs[0].artist + "\n",
                                      "Genre: " + album.songs[0].genre + "\n",
                                      Button("Remove", "remove_album", Argument("album_info", [[album.title],album_songs]))))
        if not song_displays:
            song_displays = ["You have not saved any songs."]
        if not album_displays:
            album_displays = ["You have not saved any albums."]
        return Page(state, [Header("Saved: "),
                            "Songs: \n",
                            Div(song_displays),
                            "Albums: \n",
                            Div(album_displays),
                            Button("Back","to_home")])
              
    else:  
        return Page(state, [Header("Saved: "),
                            no_saved_message + "\n",
                            Button("Back", "to_home")])

start_server(State("","", False, ALBUMS,[],[]))
