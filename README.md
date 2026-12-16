# bstellato/tap

Homebrew formulas for my tools.

| Formula | |
|---|---|
| [pdfview](https://github.com/bstellato/pdfview) | PDF viewer for terminals that show kitty-graphics images |

```sh
brew install bstellato/tap/pdfview
```

In a Brewfile:

```ruby
brew "bstellato/tap/pdfview", trusted: true
```

`update.py` writes the pdfview formula for a release. The Update workflow runs it every
day and commits the result once it installs and passes its test. To not wait for it:

```sh
gh workflow run update.yml --repo bstellato/homebrew-tap
```
