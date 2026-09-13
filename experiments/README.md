# Experiments

Keep experiment inputs synthetic or explicitly publishable. Each experiment
should record:

- fixture version;
- command and Python version;
- selector configuration;
- expected ranking or acceptance rule;
- observed result;
- unresolved limitations.

The first useful experiment is a retrieval fixture containing context and
prompt engineering behavior without using those labels. It should test whether
mechanism signals retrieve the session and whether the score explains why.
