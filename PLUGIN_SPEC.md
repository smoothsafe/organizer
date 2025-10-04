# cleanbox.nvim Plugin Specification

## Overview

A Neovim plugin that enhances the cleanbox document processing workflow by providing fuzzy-finding and validation assistance when editing cleanbox templates.

## Goals

- Improve UX for entering tags during document processing
- Reduce friction of manual typing and typos
- Leverage Telescope for fuzzy searching
- Stay non-intrusive and optional

## Features

### Tag Picker

**Keybinding**: `<leader>t` (buffer-local)

**Command**: `:CleanboxInsertTags` (buffer-local)

**Behavior**:
1. User places cursor on a `tags:` line
2. Triggers keybinding or command
3. Telescope picker opens showing available tags
4. User can:
   - Type to fuzzy search tags
   - Tab to multi-select
   - Enter to confirm selection
5. Selected tags are inserted on current line as comma-separated list
6. If tags already exist on the line, append new selections

**Tag source**:
- Tags are passed by cleanbox when opening neovim via: `nvim -c "lua vim.g.cleanbox_tags = {...}" template.txt`
- Plugin reads from `vim.g.cleanbox_tags` global variable
- If variable not set, plugin is inactive (no keybindings, no commands)


## Technical Requirements

### Dependencies

**Required**:
- Neovim 0.9+ (for modern lua APIs)
- telescope.nvim (for fuzzy finding)

### Installation

Standard plugin installation via any plugin manager:

```lua
-- lazy.nvim
{
  'username/cleanbox.nvim',
  dependencies = { 'nvim-telescope/telescope.nvim' },
}

-- packer.nvim
use {
  'username/cleanbox.nvim',
  requires = { 'nvim-telescope/telescope.nvim' },
}
```

### Configuration

**Minimal config** (uses defaults):
```lua
require('cleanbox').setup()
```

**Custom config**:
```lua
require('cleanbox').setup({
  -- Keybindings (can be disabled by setting to false)
  mappings = {
    insert_tags = '<leader>t',
  },
})
```

## File Structure

```
cleanbox.nvim/
├── lua/
│   └── cleanbox/
│       ├── init.lua           # Setup and config
│       └── picker.lua         # Tag picker logic with Telescope
├── plugin/
│   └── cleanbox.lua           # Plugin entry point
└── README.md
```

## User Experience

### First-time Setup

1. Install plugin via plugin manager
2. No additional configuration required (works out of the box)
3. When cleanbox opens a template, plugin activates automatically

### Workflow

1. User runs `cleanbox process /path/to/life`
2. Cleanbox opens neovim with template and passes tags via `vim.g.cleanbox_tags`
3. Plugin automatically activates (keybindings and commands available)
4. User fills in dates and descriptions
5. On `tags:` line, presses `<leader>t`
6. Telescope opens with tag list
7. User fuzzy searches and selects tags
8. Tags inserted automatically
9. Repeat for each file
10. Save and quit - cleanbox processes the files

## Non-Goals

- Not a general-purpose tagging plugin
- Not a file manager integration
- Not responsible for file processing (cleanbox handles that)
- No custom template generation (cleanbox handles that)

