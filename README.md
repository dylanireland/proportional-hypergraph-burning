# Counterexamples and a sharp bound for proportional hypergraph burning

By Dylan Ireland, December 2026. Not peer reviewed. Corrections are welcome: please open an issue.

In a paper of 2026 A. Burgess, J. Hawkin, A. Howse, C. Jones and D. Pike studied how something spreads through
overlapping groups when a group follows as soon as a fixed share of its members has it [1]. They stated four
conjectures. All four are false. The paper in this repository, [paper.tex](paper.tex), shows this for the first two
and says what is true instead. The other two were refuted first by Zixuan He, in December 2026 [4, 5]. For these the
paper has smaller examples, which were found independently.

The paper is on Hexagon: [hexagon:2612.10699](https://hexagonmath.org/2612.10699).

## The process

Take some points and some groups of points. The groups may overlap. Mathematicians call this a hypergraph, and
the groups its edges. Choose a share p between 0 and 1. Some points are set on fire. If at least the share p of
the points of a group burns, then in the next round the whole group burns. What burns goes on burning.

An example with the five points a, b, c, d, e, the two groups {a, b, c} and {c, d, e}, and p = 2/5. A group of
three needs two burning points, because one is less than 2/5 of three.

| Set on fire | What happens |
| --- | --- |
| a, b | c catches fire, then nothing more: the second group has only one burning point |
| a, d | nothing |
| a, b, d | c catches fire, then e: everything burns |

No two points are enough here. The smallest number of points that is enough is called the lazy burning number.
For this example it is 3.

There is also a game: in every round you set one new point on fire while the fire spreads. The smallest number
of rounds after which everything can burn is called the burning number.

## The questions and the answers

1. (Conjectures 2.23 and 2.24.) Suppose that the groups hang together and that every group can spread the fire.
   Is it always enough to set the share p of all n points on fire, rounded up? No. In the example this would be
   2 of 5 points, and 3 are needed. It is true for p = 1/2, 1/3, 1/4 and so on, which was proved in [1], and
   for no other p. The paper gives the exact largest lazy burning number for every p and every n.
2. (Conjecture 3.13.) If two shares p and q give the same lazy burning number, do they give the same burning
   number? No, as Zixuan He showed first [4]. A small example: take four points and the groups {1, 2} and
   {1, 2, 3, 4}. For p = 1/4 and for q = 1/2 one point is enough, but the game takes 2 rounds for p and 3 rounds
   for q.
3. (Conjecture 5.1.) A block design is a very regular system of groups: any two points lie together in the same
   number of groups. Such a system can have many or few symmetries. In a table of small designs the ones with
   more symmetries never had the smaller lazy burning number. Is this always so? No. The first examples are those
   of Zixuan He [5], where any two points lie together in three groups and the smallest designs have 49 points. The
   paper here has two designs with 31 points, with groups of three, in which any two points lie in exactly one
   group: one has 465 symmetries and lazy burning number 3, the other has only 256 symmetries and lazy burning
   number 4. With fewer points this does not happen for designs of this kind.

## Check it

    python3 verify.py

This needs Python 3.8 or later and no other packages, and it takes less than a minute. The last line has to be
CONFIRMED. The program knows only the rules of the process. It finds the largest lazy burning number for up to 6
points by trying everything, plays the game for the small examples, builds the designs from their descriptions,
and counts their symmetries.

    python3 second_check.py

This program shares no code with the first one. It reads the designs from [designs.json](designs.json), where
every group is written down, and finds all numbers again in other ways. It also checks the steps of the proof for
the design with 256 symmetries.

The programs only cover small cases. That the formula holds for every p and every n rests on the proof, which
does not use them.

## Earlier work

- Burgess, Hawkin, Howse, Jones and Pike [1] introduced the process with a share p, proved the bound for p = 1/m,
  deduced the upper bound for all p up to 1/2, and computed the table of designs that led to Conjecture 5.1.
  They also noticed that their proof does not work for other p, with a group of the same kind as in the example
  above.
- Burgess, Danziger, Jones, Marbach and Pike [2] studied the process on designs with groups of three. The fact
  that 31 points are the least possible uses a theorem of Doyen and Teirlinck that is quoted there.
- Zixuan He refuted Conjecture 3.13 [4] and Conjecture 5.1 [5] in two preprints of 21 December 2026. The first one
  also shows that the two burning numbers can differ as much as one likes. The paper here proves this again with
  the same groups of points. The first two conjectures are not in these preprints.
- If all groups have the same size k and a group burns only when one last point is missing, the largest lazy burning
  number is in [public notes of 5 December 2026](https://github.com/FlareZ123/sniper/blob/main/problems/hypergraph-burning-density-and-sources/im-results/complement-spectrum-and-density-critic.md).
  It is also in a [preprint of Zixuan He](https://worldresearchstate.com/research/papers/WRS-P011875/v/1/) of
  21 December 2026. It has the same form as the formula here for p above 1/2.
- Burning of graphs, where all groups have two points, goes back to Bonato, Janssen and Roshanbin [3].

How the work was made is stated in the Acknowledgments of the paper.

1. A. C. Burgess, J. A. Hawkin, A. J. M. Howse, C. W. Jones and D. A. Pike, [Proportional hypergraph
   burning](https://doi.org/10.4153/S0008414X26102120), *Canadian Journal of Mathematics*, 24 March 2026.
   Preprint: [arXiv:2408.06283](https://arxiv.org/abs/2408.06283).
2. A. C. Burgess, P. H. Danziger, C. W. Jones, T. G. Marbach and D. A. Pike, [Burning Steiner triple
   systems](https://arxiv.org/abs/2608.25627), preprint, 26 August 2026.
3. A. Bonato, J. Janssen and E. Roshanbin, [How to burn a graph](https://arxiv.org/abs/1507.06524), *Internet
   Mathematics* 12 (2016), 85-100.
4. Z. He, [Equal lazy burning numbers can hide arbitrarily different burning
   times](https://worldresearchstate.com/research/papers/WRS-P011983/v/1/), preprint WRS-P011983, 21 December 2026.
5. Z. He, [More symmetry and fewer generators in triple designs of index
   three](https://worldresearchstate.com/research/papers/WRS-P011886/v/1/), preprint WRS-P011886, 21 December 2026.

The paper has the full list of references.

## License and citation

Programs: MIT License. Paper, designs and text: CC BY 4.0. See [LICENSE](LICENSE) and
[LICENSE-TEXT.md](LICENSE-TEXT.md). To cite this work, use [CITATION.cff](CITATION.cff) or the "Cite this
repository" button on GitHub.
