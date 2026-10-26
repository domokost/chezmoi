-- Hackerman (omarchy) palette on catppuccin mocha, with a darker background
return {
  {
    "catppuccin/nvim",
    name = "catppuccin",
    priority = 1000,
    opts = {
      flavour = "mocha",
      color_overrides = {
        mocha = {
          rosewater = "#d1fffe",
          flamingo = "#c4d2ed",
          pink = "#cddbf4",
          mauve = "#86a7df",
          red = "#ff5c7a",
          maroon = "#e0506b",
          peach = "#50f7d4",
          yellow = "#a4ffec",
          green = "#82fb9c",
          teal = "#4fe88f",
          sky = "#7cf8f7",
          sapphire = "#829dd4",
          blue = "#829dd4",
          lavender = "#c4d2ed",
          text = "#ddf7ff",
          subtext1 = "#c4d2ed",
          subtext0 = "#a4b4cf",
          overlay2 = "#7d89ad",
          overlay1 = "#5f6a8c",
          overlay0 = "#454d6b",
          surface2 = "#2d3450",
          surface1 = "#1f253a",
          surface0 = "#121626",
          base = "#05060b",
          mantle = "#03040a",
          crust = "#010205",
        },
      },
    },
  },
  {
    "LazyVim/LazyVim",
    opts = {
      colorscheme = "catppuccin-mocha",
    },
  },
}
