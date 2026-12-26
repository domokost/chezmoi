-- Omarchy ships this clipboard provider; other machines do not have it
local ok, clipboard = pcall(require, "config.remote_clipboard")
if ok then
  clipboard.setup()
end

-- Options are automatically loaded before lazy.nvim startup
-- Default options that are always set: https://github.com/LazyVim/LazyVim/blob/main/lua/lazyvim/config/options.lua
-- Add any additional options here
