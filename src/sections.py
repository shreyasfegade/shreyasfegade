import hero
import cards
import more


def jobs(S):
    return [
        ("hero", lambda T: hero.build(T, S)),
        *cards.jobs(),
        *more.jobs(S),
    ]
