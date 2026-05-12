# GitHub Push Troubleshooting

This note is for diagnosing GitHub push errors after moving from an old school GitHub account, `omp2g`, to a personal account, `omp200g`.

## Recommended Default Setup

Use SSH for GitHub pushes from this Mac. It avoids stale HTTPS tokens in macOS Keychain and makes account selection explicit.

Generate a dedicated SSH key for the personal account:

```bash
ssh-keygen -t ed25519 -C "om.p53307@gmail.com" -f ~/.ssh/id_ed25519_omp200g
ssh-add --apple-use-keychain ~/.ssh/id_ed25519_omp200g
pbcopy < ~/.ssh/id_ed25519_omp200g.pub
```

Add the copied public key to GitHub:

```text
GitHub -> Settings -> SSH and GPG keys -> New SSH key
```

Configure SSH in `~/.ssh/config`:

```sshconfig
Host github.com
  HostName github.com
  User git
  IdentityFile ~/.ssh/id_ed25519_omp200g
  IdentitiesOnly yes
  AddKeysToAgent yes
  UseKeychain yes
```

Test the connection:

```bash
ssh -T git@github.com
```

Expected result: GitHub should say the authenticated account is `omp200g`.

## Convert Repos To SSH Remotes

For each repository:

```bash
git remote -v
git remote set-url origin git@github.com:OWNER/REPO.git
```

Replace `OWNER/REPO` with the actual GitHub repository path.

Example:

```bash
git remote set-url origin git@github.com:omp200g/example-repo.git
```

## If Using HTTPS Instead

If continuing with HTTPS, clear old GitHub credentials from macOS Keychain:

```bash
printf "protocol=https\nhost=github.com\n\n" | git credential-osxkeychain erase
```

The next push should ask for credentials. Use:

```text
Username: omp200g
Password: GitHub Personal Access Token
```

Do not use the GitHub account password for Git pushes.

## Per-Repo Checks

Run these inside any repository that has push problems:

```bash
git remote -v
git branch -vv
git config user.name
git config user.email
```

What to check:

- `git remote -v` shows where pushes go.
- `git branch -vv` shows which remote branch the current branch tracks.
- `user.name` and `user.email` control commit authorship, not push authentication.

## Common Errors

### `Permission denied (publickey)`

SSH authentication failed.

Likely causes:

- No SSH key exists on the Mac.
- The public key was not added to GitHub.
- SSH is using the wrong key.
- The key belongs to the old `omp2g` account.

Useful checks:

```bash
ssh -T git@github.com
ssh-add -l
cat ~/.ssh/config
```

### `remote: Permission to OWNER/REPO denied to omp2g`

GitHub is authenticating as the old school account.

Likely cause: stale HTTPS token in macOS Keychain.

Fix:

```bash
printf "protocol=https\nhost=github.com\n\n" | git credential-osxkeychain erase
```

Then authenticate again as `omp200g`.

### `Repository not found`

Possible causes:

- The remote URL is wrong.
- The repository is private and `omp200g` does not have access.
- Git is authenticating as the wrong account.

Check:

```bash
git remote -v
ssh -T git@github.com
```

### `non-fast-forward`

Authentication is working, but the local branch is behind the remote branch.

Usually fix with:

```bash
git pull --rebase
git push
```

Resolve conflicts if Git reports any.

## Recommended Workflow

For personal projects:

```bash
git remote set-url origin git@github.com:omp200g/REPO.git
git push -u origin BRANCH_NAME
```

For fork-based projects:

```bash
git remote -v
git remote rename origin upstream
git remote rename fork origin
git push -u origin BRANCH_NAME
```

Use `upstream` for the original project and `origin` for your own fork.

## References

- GitHub SSH setup: https://docs.github.com/en/authentication/connecting-to-github-with-ssh/generating-a-new-ssh-key-and-adding-it-to-the-ssh-agent
- Add SSH key to GitHub: https://docs.github.com/en/authentication/connecting-to-github-with-ssh/adding-a-new-ssh-key-to-your-github-account
- Multiple GitHub accounts: https://docs.github.com/en/account-and-profile/how-tos/account-management/managing-multiple-accounts
