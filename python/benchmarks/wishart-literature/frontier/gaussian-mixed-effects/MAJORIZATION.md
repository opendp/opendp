# Use the complete contribution sensitivity triple

Follow-up to [ROW_REPLACEMENT.md](ROW_REPLACEMENT.md). Research design note,
2026-11-28. Bounds are for fixed public group slots and exact real arithmetic;
do not transfer them to private group sizes or relabeling.

For nonnegative integer row replacement counts r, with support <= L0,
sum <= L1, maximum <= Linf, set T=min(L1,L0*Linf). If Linf=0 or T=0
the contribution is zero. Otherwise let q=floor(T/Linf), s=T-q*Linf.
If only n slots exist replace L0 by min(L0,n). The packed vector

    r* = (Linf repeated q times, s if positive, zeros)

is feasible and weakly majorizes every allowed r: the sum of its largest
k coordinates equals min(k*Linf,T), bounding the corresponding sum for r.
Thus every monotone symmetric convex loss is bounded by its value at r*.
In particular the maximum p-th power of the Lp norm for p>=1 is
q*Linf^p+s^p, attained at r*. For p=2, this improves the minimum of
L0*Linf^2, L1*Linf and L1^2 whenever the remainder is informative.
This is an allocation envelope, not necessarily attained by the moment
query itself. For equal-sized orthogonally released groups with per-row
sensitivity S_m it gives squared sensitivity S_m^2*(q*Linf^2+s^2).
Do not substitute this L2 envelope for an aligned sum in a common
released block; in that case the linear telescoping bound is S_m*T.

For heterogeneous public row-sensitivity coefficients a_i>=0, if each
group has the same cap Linf and sufficiently many slots, order a_i
decreasingly. Rearrangement followed by the partial-sum inequalities
gives the exact upper envelope of sum (a_i*r_i)^p:

    Linf^p * sum_{i=1}^q a_i^p + s^p * a_{q+1}^p.

Omit the remainder term if s=0. p=1 gives the aligned-sum envelope;
p=2 gives the orthogonal envelope. Different per-group caps can use
the common cap as a safe relaxation, but exact heterogeneous-cap and
support-constrained allocation is a different optimization problem.

For disjoint classes with up to H groups affected per class, apply
the same packing rule to class totals, with cap C=H*Linf and budget T,
also truncated by the total capacity of available classes. For unequal
class sensitivities use the weighted formula when its hypotheses hold.
Without a class occupancy bound, many contributions may align in a
single class; L0 alone does not justify root-L0 scaling.

For soft classes, let A have column i equal to the nonnegative public
interpolation weight vector w(m_i) times the row sensitivity bound S_mi.
The telescoping upper envelope is ||A*r||_2. The full triple matters:
maximize the convex function ||A*r||_2^2 over
0<=r_i<=Linf, sum r_i<=T. Its vertices have full coordinates and at
most one partial coordinate; those vertices have support <=L0. Because
A is nonnegative, a maximum occurs at a packed allocation with total T
(assuming enough slots). Enumerate placements of q full contributions
and one remainder for small public problems, or use a certified upper
bound. Sorting by column norm alone is not exact in general, since
the cross terms A_i^T A_j affect the objective. No new runtime optimizer
is proposed. The same argument applies to a pooled within block if
a valid nonnegative per-group vector envelope is established first.

Caution: the packing argument optimizes convex objectives in row counts.
Do not simply evaluate a nonlinear group-change bound at the packed
vector after introducing a whole-group sensitivity cap or a sharper
multi-row bound. E.g. with h(r)=min(r,2), L0=2,L1=Linf=4, sum h(r)^2
is 4 at (4,0) but 8 at (2,2). Use a valid convex relaxation or optimize
the new allocation objective directly. Deriving direct multi-row change
geometry remains the next step.

Validation: exhaustive enumeration of 900 small triples/slot counts
(n=1..5, L0=0..n, Linf=0..4, L1=0..n*Linf+1), 132206 feasible vectors
in total. Checked all partial sums and the maxima of L1, squared L2,
weighted L1 and weighted squared L2 with decreasing weights n..1.
All checks passed. This is verification of the allocation formulas,
not a statistical benchmark or native privacy test. No production changes.
