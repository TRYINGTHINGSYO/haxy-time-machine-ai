# Try a local search

The screenshots show a synthetic weather project. The demo contains no real user data.
Start Explore.cmd or python -m htmai.explorer and import a trusted local Git folder.

![Local search window](welcome.png)

Enter a term from a commit or a source file and press Enter. In this example, cache
finds the original forecast policy and the subsequent storm alert change.
Select a result to compare the line range with the diff. Deleted lines reference their parent commit.

![A search for cache in the synthetic weather project](explorer.png)

Reimport the same name and path after committing a change. The terminal remains available with Haxy.exe.
