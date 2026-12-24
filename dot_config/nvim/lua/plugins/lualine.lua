return {
  -- the opts function can also be used to change the default opts:
  {
    "nvim-lualine/lualine.nvim",
    event = "VeryLazy",
    opts = function(_, opts)
      opts.options.section_separators = { left = "", right = "" }
      opts.options.component_separators = "|"
      opts.sections.lualine_a = {
        { "mode", separator = { left = "", right = "" }, right_padding = 1 },
      }
      opts.sections.lualine_z = {
        { "location", separator = { right = "" }, left_padding = 1 },
      }
    end,
  },
}
