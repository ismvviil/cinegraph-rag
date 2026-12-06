// Colors and small helpers shared by all components.
export const colors = {
  bg: "#0e0e13",
  surface: "#1a1a22",
  surface2: "#23232e",
  border: "#2c2c38",
  accent: "#e50914",
  accent2: "#ff5a36",
  text: "#f3f3f7",
  muted: "#9a9aa8",
  danger: "#ff6b6b",
  star: "#ffc83d",
};

// Each movie card gets a color band from its main genre.
const GENRE_COLORS = {
  Action: "#e5484d", Adventure: "#f5a524", Animation: "#3ea6ff", Comedy: "#f7c948",
  Crime: "#8b5cf6", Documentary: "#6b7280", Drama: "#14b8a6", Family: "#ec7bb4",
  Fantasy: "#a78bfa", History: "#b08968", Horror: "#b91c1c", Music: "#22c55e",
  Mystery: "#6366f1", Romance: "#f472b6", "Science Fiction": "#06b6d4", Thriller: "#f97316",
  War: "#78716c", Western: "#d97706",
};
export const genreColor = (genre) => GENRE_COLORS[genre] ?? colors.accent;
