"""Evaluation questions. Each has an expected result that is checked automatically.

mode "all"    : every item in `expected` must appear in the answer (score = share found)
mode "any"    : at least one item must appear (score 1 or 0)
mode "refuse" : the bot must say it does not have the information (score 1 or 0)
"""

QUESTIONS = [
    # --- Graph: exact facts about who made / played in what ---
    dict(category="Graph", mode="all", question="Which movies did Christopher Nolan direct?",
         expected=["Inception", "Interstellar", "Memento", "The Prestige", "Batman Begins",
                   "Insomnia", "The Dark Knight", "The Dark Knight Rises"]),
    dict(category="Graph", mode="all", question="Which movies did Quentin Tarantino direct?",
         expected=["Pulp Fiction", "Reservoir Dogs", "Inglourious Basterds", "Django Unchained",
                   "Kill Bill: Vol. 1", "Kill Bill: Vol. 2", "The Hateful Eight", "Jackie Brown"]),
    dict(category="Graph", mode="all", question="Who directed Titanic?", expected=["James Cameron"]),
    dict(category="Graph", mode="all", question="Who starred in The Dark Knight?",
         expected=["Christian Bale", "Heath Ledger", "Aaron Eckhart"]),
    dict(category="Graph", mode="all", question="Which movies did Brad Pitt and Edward Norton both appear in?",
         expected=["Fight Club"]),
    dict(category="Graph", mode="all", question="Which movies have both Tom Hanks and Robin Wright?",
         expected=["Forrest Gump"]),
    # --- Multi-hop: two steps through the graph ---
    dict(category="Multi-hop", mode="all",
         question="Which actors played in both a Nolan and a Tarantino movie?",
         expected=["Leonardo DiCaprio"]),
    dict(category="Multi-hop", mode="all",
         question="Which actors worked with both Steven Spielberg and Martin Scorsese?",
         expected=["Leonardo DiCaprio"]),
    dict(category="Multi-hop", mode="all",
         question="Which actors appeared in both a Christopher Nolan and a Martin Scorsese movie?",
         expected=["Leonardo DiCaprio"]),
    # --- Vector: meaning and themes ---
    dict(category="Vector", mode="any", question="Recommend a movie about dreams and memory.",
         expected=["Inception", "Eternal Sunshine of the Spotless Mind", "Total Recall", "Memento",
                   "Paprika", "Vanilla Sky"]),
    dict(category="Vector", mode="any", question="Recommend a movie about a robot who falls in love.",
         expected=["WALL-E", "A.I. Artificial Intelligence", "Her", "Ex Machina", "Bicentennial Man"]),
    dict(category="Vector", mode="any", question="Funny family movies with talking animals",
         expected=["Madagascar", "Zootopia", "Shrek", "Ice Age", "Babe", "Finding Nemo", "Kung Fu Panda",
                   "Barnyard", "Cats & Dogs"]),
    dict(category="Vector", mode="any", question="Movies about surviving alone in space",
         expected=["Gravity", "The Martian", "Apollo 13", "Moon", "Interstellar", "Sunshine"]),
    dict(category="Vector", mode="any", question="Scary movies about haunted houses",
         expected=["The Conjuring", "Poltergeist", "The Haunting", "Insidious", "The Amityville Horror",
                   "House on Haunted Hill", "The Others"]),
    # --- Hybrid: graph + meaning ---
    dict(category="Hybrid", mode="any", question="Sci-fi movies with Matt Damon",
         expected=["The Martian", "Elysium", "Titan A.E.", "The Adjustment Bureau", "Interstellar"]),
    dict(category="Hybrid", mode="any", question="Action movies with Bruce Willis",
         expected=["Die Hard", "Live Free or Die Hard", "Armageddon", "RED", "The Fifth Element"]),
    dict(category="Hybrid", mode="any", question="Crime movies directed by Martin Scorsese",
         expected=["Goodfellas", "Casino", "The Departed", "Taxi Driver", "Mean Streets"]),
    dict(category="Hybrid", mode="any", question="Sci-fi movies similar to Interstellar with the same actor?",
         expected=["Contact", "The Martian", "Inception"]),
    # --- Refusal: the data cannot answer, the bot must say so ---
    dict(category="Refusal", mode="refuse", question="Tell me about the TV series Prison Break."),
    dict(category="Refusal", mode="refuse", question="Who won the Oscar for best picture in 2030?"),
    dict(category="Refusal", mode="refuse", question="What is the plot of Avatar 5?"),
]
