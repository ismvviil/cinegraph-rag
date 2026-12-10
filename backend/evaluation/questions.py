"""Evaluation questions. Each has an expected result that is checked automatically.

mode "all"    : every item in `expected` must appear in the answer (score = share found)
mode "any"    : at least one item must appear (score 1 or 0)
mode "refuse" : the bot must say it does not have the information (score 1 or 0)

`reference` is a hand-written correct answer (checked against the TMDB 5000 data).
It is only used by the RAGAS evaluation (run_ragas.py), for context recall and
context precision.
"""

QUESTIONS = [
    # --- Graph: exact facts about who made / played in what ---
    dict(category="Graph", mode="all", question="Which movies did Christopher Nolan direct?",
         expected=["Inception", "Interstellar", "Memento", "The Prestige", "Batman Begins",
                   "Insomnia", "The Dark Knight", "The Dark Knight Rises"],
         reference="Christopher Nolan directed Memento (2000), Insomnia (2002), Batman Begins (2005), "
                   "The Prestige (2006), The Dark Knight (2008), Inception (2010), "
                   "The Dark Knight Rises (2012) and Interstellar (2014)."),
    dict(category="Graph", mode="all", question="Which movies did Quentin Tarantino direct?",
         expected=["Pulp Fiction", "Reservoir Dogs", "Inglourious Basterds", "Django Unchained",
                   "Kill Bill: Vol. 1", "Kill Bill: Vol. 2", "The Hateful Eight", "Jackie Brown"],
         reference="Quentin Tarantino directed Reservoir Dogs (1992), Pulp Fiction (1994), Jackie Brown (1997), "
                   "Kill Bill: Vol. 1 (2003), Kill Bill: Vol. 2 (2004), Inglourious Basterds (2009), "
                   "Django Unchained (2012) and The Hateful Eight (2015)."),
    dict(category="Graph", mode="all", question="Who directed Titanic?", expected=["James Cameron"],
         reference="Titanic (1997) was directed by James Cameron."),
    dict(category="Graph", mode="all", question="Who starred in The Dark Knight?",
         expected=["Christian Bale", "Heath Ledger", "Aaron Eckhart"],
         reference="The Dark Knight (2008) stars Christian Bale, Heath Ledger, Aaron Eckhart, Michael Caine, "
                   "Maggie Gyllenhaal, Gary Oldman and Morgan Freeman."),
    dict(category="Graph", mode="all", question="Which movies did Brad Pitt and Edward Norton both appear in?",
         expected=["Fight Club"],
         reference="Brad Pitt and Edward Norton both appear in Fight Club (1999)."),
    dict(category="Graph", mode="all", question="Which movies have both Tom Hanks and Robin Wright?",
         expected=["Forrest Gump"],
         reference="Tom Hanks and Robin Wright both appear in Forrest Gump (1994)."),
    # --- Multi-hop: two steps through the graph ---
    dict(category="Multi-hop", mode="all",
         question="Which actors played in both a Nolan and a Tarantino movie?",
         expected=["Leonardo DiCaprio"],
         reference="Leonardo DiCaprio played in Christopher Nolan's Inception (2010) and in "
                   "Quentin Tarantino's Django Unchained (2012)."),
    dict(category="Multi-hop", mode="all",
         question="Which actors worked with both Steven Spielberg and Martin Scorsese?",
         expected=["Leonardo DiCaprio"],
         reference="Leonardo DiCaprio worked with Steven Spielberg on Catch Me If You Can (2002) and with "
                   "Martin Scorsese on films such as The Departed (2006). Ben Kingsley and Ray Winstone "
                   "also worked with both directors."),
    dict(category="Multi-hop", mode="all",
         question="Which actors appeared in both a Christopher Nolan and a Martin Scorsese movie?",
         expected=["Leonardo DiCaprio"],
         reference="Leonardo DiCaprio appeared in Nolan's Inception (2010) and in Scorsese movies such as "
                   "The Departed (2006). Liam Neeson (Batman Begins, Gangs of New York) and Matthew "
                   "McConaughey (Interstellar, The Wolf of Wall Street) also appeared in both."),
    # --- Vector: meaning and themes ---
    dict(category="Vector", mode="any", question="Recommend a movie about dreams and memory.",
         expected=["Inception", "Eternal Sunshine of the Spotless Mind", "Total Recall", "Memento",
                   "Paprika", "Vanilla Sky"],
         reference="Inception, about a thief who enters people's dreams, or Eternal Sunshine of the "
                   "Spotless Mind, about a couple who erase their memories of each other."),
    dict(category="Vector", mode="any", question="Recommend a movie about a robot who falls in love.",
         expected=["WALL-E", "A.I. Artificial Intelligence", "Her", "Ex Machina", "Bicentennial Man"],
         reference="WALL-E, about a lonely robot who falls in love with another robot, or "
                   "Bicentennial Man, about a robot who wants to become human and falls in love."),
    dict(category="Vector", mode="any", question="Funny family movies with talking animals",
         expected=["Madagascar", "Zootopia", "Shrek", "Ice Age", "Babe", "Finding Nemo", "Kung Fu Panda",
                   "Barnyard", "Cats & Dogs"],
         reference="Funny family movies with talking animals include Madagascar, Zootopia, Ice Age "
                   "and Finding Nemo."),
    dict(category="Vector", mode="any", question="Movies about surviving alone in space",
         expected=["Gravity", "The Martian", "Apollo 13", "Moon", "Interstellar", "Sunshine"],
         reference="The Martian, about an astronaut stranded alone on Mars, and Gravity, about an astronaut "
                   "stranded in space after an accident."),
    dict(category="Vector", mode="any", question="Scary movies about haunted houses",
         expected=["The Conjuring", "Poltergeist", "The Haunting", "Insidious", "The Amityville Horror",
                   "House on Haunted Hill", "The Others"],
         reference="Scary haunted-house movies include The Conjuring, Poltergeist, Insidious and The Others."),
    # --- Hybrid: graph + meaning ---
    dict(category="Hybrid", mode="any", question="Sci-fi movies with Matt Damon",
         expected=["The Martian", "Elysium", "Titan A.E.", "The Adjustment Bureau", "Interstellar"],
         reference="Matt Damon's science fiction movies include The Martian (2015), Elysium (2013), "
                   "The Adjustment Bureau (2011) and Titan A.E. (2000)."),
    dict(category="Hybrid", mode="any", question="Action movies with Bruce Willis",
         expected=["Die Hard", "Live Free or Die Hard", "Armageddon", "RED", "The Fifth Element"],
         reference="Bruce Willis action movies include Die Hard (1988), The Fifth Element (1997), "
                   "Armageddon (1998) and RED (2010)."),
    dict(category="Hybrid", mode="any", question="Crime movies directed by Martin Scorsese",
         expected=["Goodfellas", "Casino", "The Departed", "Taxi Driver", "Mean Streets"],
         reference="Martin Scorsese directed crime movies such as Mean Streets (1973), Taxi Driver (1976), "
                   "GoodFellas (1990), Casino (1995) and The Departed (2006)."),
    dict(category="Hybrid", mode="any", question="Sci-fi movies similar to Interstellar with the same actor?",
         expected=["Contact", "The Martian", "Inception"],
         reference="Contact (1997) also stars Matthew McConaughey, The Martian (2015) also stars "
                   "Jessica Chastain, and Inception (2010) also stars Michael Caine."),
    # --- Refusal: the data cannot answer, the bot must say so ---
    dict(category="Refusal", mode="refuse", question="Tell me about the TV series Prison Break.",
         reference="The movie data does not contain information about the TV series Prison Break."),
    dict(category="Refusal", mode="refuse", question="Who won the Oscar for best picture in 2030?",
         reference="The movie data does not contain information about the 2030 Oscars."),
    dict(category="Refusal", mode="refuse", question="What is the plot of Avatar 5?",
         reference="The movie data does not contain information about Avatar 5."),
]
