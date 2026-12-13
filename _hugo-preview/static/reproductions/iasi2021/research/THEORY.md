# Alternative derivations of the extended pulse

The model asks which features of a migration history survive recombination. The derivations connect the time distribution of migration to observable tract lengths and ancestry linkage disequilibrium (ALD). Numbered equations link to their counterparts in Iasi, Ringbauer and Peter. The guide sometimes rewrites the paper’s expressions in normalized notation. Equations without numbers are intermediate steps or additional derivations. [Published article](https://doi.org/10.1093/molbev/msab210)

## Notation
The following normalization lets us treat the contributed ancestry as a distribution over migration ages.

$$
\begin{aligned}
\alpha&=\int_0^\infty m(t)\,\mathrm{d}t,\\
w(t)&=\frac{m(t)}{\alpha}.
\end{aligned}
$$

Integrating $w$ over an age interval gives the fraction of contributed ancestry entering in that interval. Selecting ancestry by length and sampling tracts by count give different age distributions because older ancestry has had more time to break into pieces.

The integral for $\alpha$ treats cohorts as additive. Later migrants can replace earlier contributions, which changes the weights. [Paper, model setup and Eqs. (1)–(8)](research/article.pdf#page=4) · [Replacement](#equations/decay-and-replacement)

### Symbols

- $t$ — Age before the sample, in generations.
- $\ell$ — Genetic distance, in Morgans.
- $m(t)$ — Ancestry contributed per generation at age $t$.
- $\alpha$ — Total contributed ancestry in the low-admixture approximation.
- $w(t)$ — Normalized age density of a random unit of contributed ancestry.
- $T$ — Age drawn from $w$.
- $\mu=t_m$ — Mean age, $\mathbb{E}[T]$, in generations.
- $T_i$ — Paper’s notation for the age of a tract sampled by count.
- $L$ — Length of a tract sampled by count, in Morgans.
- $D(\ell)$ — Modeled ALD at distance $\ell$.
- $Q(\ell)$ — Background-subtracted ALD scaled to $Q(0)=1$.

## Two-locus covariance
Each migrant carries donor ancestry at both loci. Conditioning on whether the haplotype is migrant or resident gives

$$
\begin{aligned}
C_{\mathrm{mix}}&=(1-p)C+p(1-p)(1-x)(1-y),\\
C_{\mathrm{next}}&=(1-r)C_{\mathrm{mix}}.
\end{aligned}
$$

In the first line, $(1-p)C$ is the resident contribution. The migrant group has zero within-group ancestry covariance because both indicators are one. The remaining term comes from mixing two groups with different mean ancestry at each locus. Its factors $1-x$ and $1-y$ are those contrasts. For general marker alleles, the new term uses the migrant–resident allele-frequency differences, and the old term also includes the migrant group’s own covariance weighted by $p$.

The second line assumes migration precedes random mating and recombination. Recombination places the two loci on independently sampled parental haplotypes and removes a fraction $r$ of the association in expectation. In the paper’s notation, the new covariance supplied by a single pulse and the subsequent decay are

$$
D_t=p(1-p)\Delta_x\Delta_y.\tag{4}
$$

$$
D_s\approx D_t e^{-\ell(s-t)}.\tag{5}
$$

The newly mixed covariance in Eq. (4) contains the product of frequency contrasts. Equation (5) follows by iterating the retention factor $(1-r)$ and making the short-distance approximation. [Paper, Eqs. (4)–(5) and Appendix A1](research/article.pdf#page=4) · [Loh et al. (2013)](https://doi.org/10.1534/genetics.112.147330)

### Symbols

- $p$ — Immigrant fraction in one generation.
- $x,y$ — Resident donor-ancestry frequencies at the two loci.
- $C$ — Resident covariance between the two donor-ancestry indicators.
- $C_{\mathrm{mix}}, C_{\mathrm{next}}$ — Covariance immediately after migration and after recombination.
- $r$ — Recombination fraction between the two loci.
- $D_t,D_s$ — ALD at introduction and at a later time, respectively, using the paper’s forward-time notation.
- $\Delta_x,\Delta_y$ — Migrant–resident allele-frequency differences at the two markers.
- $\ell$ — Genetic distance in Morgans.

## Decay and replacement
A cohort with $t$ generations of recombination opportunities retains a fraction $(1-r)^t$ of its initial covariance. For short distances, $r\approx\ell$, and $\log(1-r)\approx-r$. Thus its retention factor is approximately $e^{-t\ell}$. Weighting this factor by the amount of ancestry arriving at each age gives

$$
Q(\ell)=\int_0^\infty w(t)e^{-\ell t}\,\mathrm{d}t.\tag{8}
$$

The product $\ell t$ is dimensionless. At zero distance the integrand integrates to one. At positive distance the exponential discounts older contributions more heavily. In forward time the same integral follows by adding the new covariance injected each generation and applying exponential decay to every prior injection. This is the source-and-decay equation in the paper’s Appendix A2.

The two-locus recursion gives each earlier contribution an additional factor $1-p_j$ for every later immigration event $j$ with migrant fraction $p_j$. At one locus, the resulting survival weight of a cohort is its entry fraction multiplied by those later factors. In continuous time this motivates

$$
m_{\mathrm{eff}}(t)=m(t)\exp\!\left[-\int_0^t m(u)\,\mathrm{d}u\right].\tag{11}
$$

The upper limit $t$ is the cohort age. The integral covers migration *after* its entry, because ages count backward from the sample. The exact discrete covariance also includes the entry factor $1-p$ and changing ancestry-frequency contrasts. With rare flow these factors are close to one. [Paper, Eqs. (6)–(8), (11) and Appendix A4–A7](research/article.pdf#page=15) · [Zhou et al. (2017)](https://doi.org/10.1038/hdy.2017.5)

### Symbols

- $\ell$ — Genetic distance in Morgans.
- $r$ — Per-generation recombination fraction.
- $t,u$ — Ages reckoned backward from the sample, in generations.
- $Q(\ell)$ — Normalized admixture LD signal.
- $w(t)$ — Density of contributed ancestry over ages.
- $p_j$ — Immigrant fraction in a later migration event $j$.
- $m(t)$ — Migration contribution at age $t$.
- $m_{\mathrm{eff}}(t)$ — Effective contribution after accounting for later replacement.

## Count-weighted tracts
Under independent Poisson splitting, a tract from a cohort of age $t$ has conditional survival $e^{-t\ell}$. Differentiating survival gives its density.

$$
f_{L\mid T_{\mathrm{tract}}}(\ell\mid t)=te^{-t\ell}.\tag{2}
$$

A unit of ancestry length from the cohort supplies approximately $t$ tracts. Therefore choosing a tract uniformly by count gives a size-biased age $T_{\mathrm{tract}}$ with density

$$
w_{\mathrm{tract}}(t)=\frac{t\,w(t)}{\mu}.\tag{1}
$$

The multiplier $t$ counts the extra opportunities for breakpoints. The denominator $\mu$ is the integral of $t\,w(t)$ and makes the result a probability density. Averaging the conditional length density over those ages gives

$$
\begin{aligned}
f(\ell)&=\int_0^\infty te^{-t\ell}w_{\mathrm{tract}}(t)\,\mathrm{d}t\\
&=\frac{\mathbb{E}[T^2e^{-\ell T}]}{\mu}.
\end{aligned}\tag{3}
$$

One factor of $T$ comes from selecting a tract by count and the other comes from differentiating its conditional survival probability. In this approximation a finite chromosome of length $G$ would supply $1+tG$ expected pieces, including the original unbroken piece. The paper neglects the 1 when expected break counts are large. [Paper, Eqs. (1)–(3)](research/article.pdf#page=4) · [Pool and Nielsen (2009)](https://doi.org/10.1534/genetics.108.094060) · [Gravel (2012)](https://doi.org/10.1534/genetics.112.139808)

### Symbols

- $t,T$ — Cohort age in generations and its random variable under ancestry-mass sampling.
- $T_{\mathrm{tract}}$ — Age of a tract chosen uniformly by count, written $T_i$ in the paper.
- $w(t)$ — Ancestry-mass age density.
- $w_{\mathrm{tract}}(t)$ — Count-weighted tract age density.
- $\mu=t_m$ — Mean ancestry age, in generations.
- $\ell$ — Tract length in Morgans.
- $f(\ell)$ — Marginal tract length density per Morgan. The conditional density fixes tract age at $t$.
- $G$ — Length of one chromosome in Morgans.
- $\mathbb{E}$ — Expectation over $w$ when applied to a function of $T$.

## ALD and tract length
A biological way to recover the same relationship is to place a window of length $\ell$ at a random point in donor ancestry. A tract of length $L$ offers $(L-\ell)_+=\max(L-\ell,0)$ Morgans of starting points that keep both ends in the same tract. Divide the expected number of valid starting points by the expected tract length to obtain the window’s survival probability.

$$
Q(\ell)=\frac{\mathbb{E}[(L-\ell)_+]}{\mathbb{E}[L]}.\tag{9}
$$

Increasing the window length removes starting positions only from tracts longer than the window. This gives the first derivative. Differentiating ordinary survival gives minus the length density, which accounts for the sign of the second derivative.

$$
Q'(\ell)=-\frac{\Pr(L>\ell)}{\mathbb{E}[L]}.
$$

$$
Q''(\ell)=\frac{f(\ell)}{\mathbb{E}[L]}.\tag{10}
$$

$Q$ starts from a uniformly sampled ancestry point. $\Pr(L>\ell)$ starts from a tract boundary. The distinction matters because randomly chosen points are more likely to fall in long tracts. Under the model, $Q'(0)=-\mu$, so $\mathbb{E}[L]=1/\mu$ and $f(\ell)=Q''(\ell)/\mu$. The equivalence assumes perfect observation and ignores chromosome ends, ancestry-preserving joins and drift. [Paper, Eqs. (9)–(10) and Appendix A8–A11](research/article.pdf#page=16) · [Assumptions behind joins](#equations/recombination-between-donor-tracts)

### Symbols

- $L$ — Length of a tract sampled by count, in Morgans.
- $\ell$ — Length of a test interval, in Morgans.
- $(L-\ell)_+$ — Positive part, equal to $\max(L-\ell,0)$.
- $Q(\ell)$ — Survival of the interval from a random ancestry point, or normalized ALD under the model.
- $Q',Q''$ — First and second derivatives with respect to $\ell$.
- $\Pr(L>\ell)$ — Tract survival probability from a tract boundary.
- $f(\ell)$ — Tract length density.
- $\mathbb{E}[L]$ — Mean tract length.
- $\mu=t_m$ — Mean age of contributed ancestry.

## Gamma and Lomax
Suppose the migration age $T$ is Gamma with shape $k$ and scale $\theta=\mu/k$. The Gamma rate is $1/\theta$. Multiplying the density by $e^{-\ell t}$ shifts the rate to $1/\theta+\ell$. The ratio of the new and old integrals is the ALD kernel.

$$
Q(\ell)=(1+\theta\ell)^{-k}.\tag{20}
$$

The paper parameterizes duration as $t_d=4\mu/\sqrt{k}$. The variance of the Gamma age is $k\theta^2$, so $t_d$ is four standard deviations of ancestry age. It is a width parameter. The Gamma has an infinite older tail, and the population simulations use a finite window.

Multiplying a Gamma density by $t$ and renormalizing increases the shape by one and leaves the scale fixed. Thus $T_{\mathrm{tract}}$ has shape $k+1$, scale $\theta$, mean $(k+1)\theta$ and variance $(k+1)\theta^2$. Integrating the conditional tract survival over this new age distribution, then differentiating, gives

$$
\Pr(L>\ell)=(1+\theta\ell)^{-(k+1)}.
$$

$$
f(\ell)=(k+1)\theta(1+\theta\ell)^{-(k+2)}.\tag{17}
$$

The three powers have distinct meanings. The magnitude of the exponent is $k$ for normalized ALD, $k+1$ for survival of a randomly counted tract and $k+2$ for its density. The tract length is Lomax with shape $k+1$ and scale $1/\theta$ **Morgans**, despite the Gamma age scale $\theta$ being in generations. The mean and variance follow from the first two moments of this Lomax density.

$$
\mathbb{E}[L]=\frac{1}{\mu}.\tag{18}
$$

$$
\operatorname{Var}(L)=\frac{k+1}{(k-1)\mu^2},\quad k>1.\tag{19}
$$

At fixed mean age, duration increases tract-length variance through the factor $(k+1)/(k-1)$. [Paper, Eqs. (15)–(20)](research/article.pdf#page=5) · [Figure 1 comparison](#1) · [Archived exponent](#equations/paper-and-code-differences)

### Symbols

- $T$ — Age of a random unit of contributed ancestry.
- $T_{\mathrm{tract}}$ — Age of a tract sampled by count.
- $k$ — Gamma shape of the ancestry-age distribution.
- $\theta$ — Gamma scale, $\mu/k$, in generations.
- $\mu=t_m$ — Mean ancestry age in generations.
- $t_d$ — Duration parameter, four standard deviations of ancestry age.
- $\ell$ — Genetic distance in Morgans.
- $Q(\ell)$ — Normalized ALD.
- $L, f(\ell)$ — Tract length and its density per Morgan.

## Pulse and constant migration
At fixed $\mu$, sending $k$ to infinity shrinks the migration-age variance to zero. All cohorts then occur at the same age and the Gamma kernel converges to a single exponential.

$$
Q(\ell)=e^{-\mu\ell}.\tag{13b}
$$

$$
f(\ell)=\mu e^{-\mu\ell}.\tag{13a}
$$

The first line is unitless ALD. The second is a probability density per Morgan, which needs the factor $\mu$ to integrate to one. Its mean and variance are $1/\mu$ and $1/\mu^2$.

Under constant continuous-time replacement at rate $m$, the age of the most recent migration event at one locus is exponential with rate $m$. Thus the migration-age Gamma has shape 1 and rate $m$, while the count-weighted tract age has shape 2 and the same rate. The mixture yields

$$
Q(\ell)=\frac{m}{m+\ell}.\tag{21d}
$$

$$
f(\ell)=\frac{2m^2}{(m+\ell)^3}.\tag{21c}
$$

In the model, $\ell$ approximates the per-generation recombination hazard and $m$ is the per-generation replacement hazard. The first expression follows from integrating the exponential age density with the recombination factor. The second is a Lomax density with shape 2 and scale $m$ Morgans. Equation 21 is consistent with this pair. The sentence immediately before it gives $k=2$ and $t_m=2/m$, the shape and mean of the *tract-age* distribution. In the migration-age parameterization of Eq. (20), the values are $k=1$ and $t_m=1/m$.

Over a finite discrete migration period, last-migrant ages have a truncated geometric part and a nonmigrant remainder. Infinite one-way replacement would saturate the recipient with donor ancestry and violate the low-admixture assumptions. The fitted models use $k\geq2$. [Paper, Eqs. (12)–(14) and (21)](research/article.pdf#page=6)

### Symbols

- $k$ — Gamma shape of the ancestry-age distribution.
- $\mu=t_m$ — Mean ancestry age in generations.
- $\ell$ — Genetic distance in Morgans.
- $m$ — Constant replacement rate per generation.
- $Q(\ell)$ — Normalized ALD.
- $f(\ell)$ — Tract length density per Morgan.

## Slope and curvature
At each distance, tilt the age density by the retention factor $e^{-\ell t}$ and divide by $Q(\ell)$ to normalize. Under this tilted distribution let $\mathbb{E}_{\ell}$ and $\operatorname{Var}_{\ell}$ denote mean and variance. Differentiating the log transform gives

$$
\begin{aligned}
-\frac{\mathrm{d}}{\mathrm{d}\ell}\log Q(\ell)&=\mathbb{E}_{\ell}[T],\\
\frac{\mathrm{d}^{2}}{\mathrm{d}\ell^{2}}\log Q(\ell)&=\operatorname{Var}_{\ell}(T).
\end{aligned}
$$

The first derivative divides the integral of $-t$ times the tilted weight by the total tilted weight. The second derivative subtracts the squared tilted mean from the tilted second moment, leaving a nonnegative variance. Older cohorts contribute less at longer distances, so the magnitude of the slope decreases as distance grows.

At zero distance there is no tilt. The derivatives therefore give $-\mu$ for signed slope and $(t_d/4)^2$ for curvature under Gamma migration. With a finite third age moment,

$$
\log Q(\ell)=-\mu\ell+\tfrac12\operatorname{Var}(T)\ell^2+O(\ell^3).
$$

Mean time affects the first-order term. Duration affects the second-order term through the variance. A fitting window needs informative distances and enough signal to distinguish that curvature from measurement error. Recovering a unique age law from an exact transform is much easier to formulate than estimating it from noisy bins with an unknown background. [Paper, Eqs. (8) and (20)](research/article.pdf#page=5) · [Figure 2](#2)

### Symbols

- $T$ — Ancestry age in generations.
- $\ell$ — Genetic distance in Morgans.
- $Q(\ell)$ — Normalized ALD.
- $\mathbb{E}_{\ell},\operatorname{Var}_{\ell}$ — Mean and variance under the age distribution tilted by $e^{-\ell t}$.
- $\mu=t_m$ — Mean ancestry age before tilting.
- $t_d$ — Four standard deviations of the migration-age distribution.
- $O(\ell^3)$ — Remainder of order at most $\ell^3$ near zero.

## Fitting ALD
The two fitted models combine a decay kernel with a background level. The simple pulse uses an exponential kernel, and the extended pulse substitutes the Gamma kernel.

$$
D_{\mathrm{SP}}(\ell)=c+Ae^{-\mu\ell}.\tag{22}
$$

$$
D_{\mathrm{EP}}(\ell)=c+A(1+\mu\ell/k)^{-k}.\tag{23}
$$

At zero distance the modeled value is $A+c$, and at long distances it approaches $c$. The log-slope identity applies to $\log((D-c)/A)$. Taking the logarithm of $D$ directly would include the effect of the background. The fits use distances in Morgans, so a cutoff of 0.05 cM is 0.0005 M.

In the CEU application, each extended fit fixes $t_d$ and substitutes $k=(4\mu/t_d)^2$ while estimating $\mu$, $A$ and $c$. The natural-scale curve includes $c$. Figure 5B displays the logarithm of the fitted signal component. [Paper, Eqs. (22)–(23)](research/article.pdf#page=6) · [Figure 5](#5) · [CEU fitted parameters](#tables/empirical)

### Symbols

- $D_{\mathrm{SP}}$ — Modeled weighted LD for a simple pulse.
- $D_{\mathrm{EP}}$ — Modeled weighted LD for an extended pulse.
- $A$ — Weighted LD amplitude above background at zero distance.
- $c$ — Additive background weighted LD.
- $\ell$ — Genetic distance in Morgans.
- $\mu=t_m$ — Mean admixture time in generations.
- $k$ — Gamma shape.
- $t_d$ — Duration in generations.

## Perfect tract power
Define $q=1/k=(t_d/(4\mu))^2$ and rescale tract length as $Y=\mu L$, so $Y$ has mean one under both pulse models. Substituting $\ell=y/\mu$ into the Lomax density and dividing by $\mu$ gives

$$
f_Y(y)=(1+q)(1+qy)^{-(1/q+2)}.
$$

The exponential with best population likelihood also has mean one. Under the extended law, $\log(1+qY)$ is exponential with rate $1+1/q$, as seen by substituting into the survival function. Taking the expected log of the ratio between the Lomax and unit-mean exponential densities gives

$$
\begin{aligned}
D_{\mathrm{KL}}&=\log(1+q)-\frac{q}{1+q}\\
&=\tfrac12q^2+O(q^3).
\end{aligned}
$$

$D_{\mathrm{KL}}$ is the per-tract Kullback–Leibler divergence. For $n$ independent tracts the expected twice-log-likelihood separation at the population parameter values is $2nD_{\mathrm{KL}}$. Near a simple pulse this scales as $n(t_d/(4\mu))^4$. At fixed separation, quadrupling the tract count reduces the detectable relative duration by a factor of about $0.71$ in this approximation.

At $\mu=1{,}500$ and $n=10{,}000$, the exact separation is about 0.20 for a 400-generation pulse and 7.44 for a 1,000-generation pulse. These are population-likelihood calculations. Figure 2 estimates both models from each sample, and the simple pulse sits on the boundary $q=0$, so the paper uses empirical rather than standard chi-square cutoffs. [Figure 2 simulation and methods](#2/methods) · [Numerical checks](research/results/theory-checks.json)

### Symbols

- $q$ — Inverse Gamma shape, $1/k$.
- $Y$ — Tract length in units of its mean, $\mu L$.
- $y$ — Value of $Y$.
- $f_Y(y)$ — Density of the rescaled tract length.
- $\mu=t_m$ — Mean ancestry age.
- $t_d$ — Duration in generations.
- $D_{\mathrm{KL}}$ — Per-tract Kullback–Leibler divergence from the extended model to its best exponential approximation.
- $n$ — Number of independent tracts.

## Map error
Assume the map scale is positive, independent of ancestry age, and has the same distribution across distances with mean one. The measured curve is $\mathbb{E}[e^{-\ell RT}]$. Its log curvature at zero therefore measures the variance of the product $RT$.

$$
\begin{aligned}
\operatorname{Var}(RT)={}&\bigl(1+\operatorname{Var}(R)\bigr)\operatorname{Var}(T)\\
&+\mu^2\operatorname{Var}(R).
\end{aligned}
$$

To get this expression, apply the law of total variance conditional on $R$. The first term averages the age variance multiplied by $R^2$. The second is the variance of the conditional mean $R\mu$. Even in a simple pulse, where the age variance vanishes, map variation creates positive curvature. Distances that depend on SNP placement or vary in their error with window size violate this simple random-scale model. The companion’s map diagnostic evaluates finite windows using the released empirical maps. [Figure 6](#6) · [Figure S6](#S6)

### Symbols

- $R$ — Ratio of true to assigned genetic distance, independent of age in this example.
- $\ell$ — Assigned distance in Morgans.
- $R\ell$ — True distance in Morgans.
- $T$ — Age of contributed ancestry.
- $\mu=t_m$ — Mean ancestry age.
- $\operatorname{Var}$ — Variance of the indicated age, map scale, or product.

## Sampling time
Sampling $s$ generations earlier subtracts $s$ from the age of each eligible cohort. If the earlier sample still follows the entry of every cohort, so that $T>s$ for all contributors, then the retention factor becomes $e^{-\ell(T-s)}=e^{s\ell}e^{-\ell T}$.

$$
Q_s(\ell)=e^{s\ell}Q(\ell).
$$

The added term $s\ell$ is linear on the log scale. It makes the slope less negative and leaves log curvature unchanged. The signal therefore stays measurable over larger distances in this ideal shift. A Gamma age density has support down to zero. A sample with $s>0$ can predate contributors, so the appropriate mass-based transform includes conditioning.

$$
Q_s(\ell)=\mathbb{E}[e^{-\ell(T-s)}\mid T>s].
$$

The conditioning removes contributions younger than the sample and renormalizes the remainder, so in general the first formula no longer holds. To model a sample of *tracts* from this conditional ancestry mix, weight each remaining cohort by its new age $t-s$. The archived Figure 2 procedure instead shifts draws from the present-day tract-age mixture after excluding nonpositive rates. Those two designs assign different cohort weights, especially for the longest pulses. [Figure 2](#2) · [Figure 6](#6) · [Archive conventions](#equations/paper-and-code-differences)

### Symbols

- $s$ — How many generations earlier the second sample was taken.
- $T,t$ — Ancestry age relative to the original sample.
- $T-s$ — Cohort age relative to the earlier sample.
- $\ell$ — Genetic distance in Morgans.
- $Q(\ell),Q_s(\ell)$ — Normalized ALD at the original and earlier sample dates.
- $\mid$ — Conditioning on a cohort being old enough to contribute to the earlier sample.

## Recombination between donor tracts
A recombination event only ends a donor-ancestry tract if it switches to a different ancestry. If the donor fraction is $\alpha$ and ancestry on the other parental haplotype is independently donor with probability $\alpha$, the rate of observable ancestry breaks is reduced by $1-\alpha$. Under a single pulse, the elementary correction is

$$
\mathbb{E}[L]\approx\frac{1}{\mu(1-\alpha)}.\tag{A14}
$$

The denominator is the effective number of ancestry-breaking opportunities per Morgan. A fit using $1/\mu$ to translate tract mean into time would then infer an age that is too recent. This calculation isolates the correction from same-ancestry joins. Related haplotypes sharing recent ancestors further reduce opportunities to distinguish tract boundaries, and the paper’s Appendix treats that with a coalescence approximation. [Paper, Appendix A14–A19](research/article.pdf#page=17) · [Liang and Nielsen (2014)](https://doi.org/10.1534/genetics.114.162362) · [Figure 3](#3)

### Symbols

- $\alpha$ — Donor-ancestry fraction.
- $\mu=t_m$ — Age of the single pulse in generations.
- $L$ — Tract length in Morgans.
- $\mathbb{E}[L]$ — Mean tract length among counted tracts.

## Technical covariates
The simulation study rescales dating errors by the spread of estimates across fits. An alternate response takes the absolute value to describe error magnitude.

$$
E_i=\frac{\widehat t_{m,i}-t_{m,i}}{s_{\widehat t_m}}.
$$

A negative $E_i$ means the fit dates admixture too recently. The normal model in Eq. (24) regresses $E_i$ on binary simulation settings, with selected interactions. For example, the map and demography settings contribute these terms to the mean response.

$$
\beta_r R_i+\beta_d D_i+\beta_{dr} D_iR_i.\tag{24 excerpt}
$$

Each main term is the contrast when the other indicator is zero. The interaction changes the joint prediction relative to adding the two main terms. The earlier archived estimates in the companion support a reduced comparison. The published Tables S1 and S2 give the final Bayesian estimates. [Paper, Eq. (24)](research/article.pdf#page=14) · [Figure 4](#4) · [Published covariate tables](#tables/covariates)

### Symbols

- $i$ — Simulation replicate.
- $\widehat{t}_{m,i},t_{m,i}$ — Estimated and generating admixture ages for replicate $i$.
- $s_{\widehat{t}_m}$ — Across-fit standard deviation of estimated ages for the fitted model.
- $E_i$ — Standardized signed error in estimated age.
- $R_i,D_i$ — Binary indicators for variable recombination and complex demography.
- $\beta_r,\beta_d,\beta_{dr}$ — Map, demography, and joint interaction coefficients.

## Paper and code differences
**Figure 1D.** The archived R plotting code increments $k$ before drawing the panel, which gives the tract-survival exponent $k+1$. At 0.5 cM the published 2,500-generation curve ends near $-13.45$ on the log scale. The archived expression gives $-13.46$, while Eq. (20) gives $-12.63$. The later ALD fitting scripts use $k$ as in Eq. (20). [Compare the two curves](#1/explore)

**Figure 2.** The printed power methods call $k/t_m$ a scale, while the archived shape-scale Gamma uses $t_m/k$, consistent with mean $t_m$ for migration age. The tract draws use shape $k+1$. The archive sets $s=t_m-t_d/2-50$ and subtracts $s$ from the eligible rates. This places the sample 50 generations after the nominal end of the pulse. The printed closer-sample expression uses different signs. [Figure 2 methods](#2/methods)

The workflow checks the Gamma and Lomax formulas against numerical integration, verifies the discrete covariance recursion by summing cohort contributions, and checks the closed-form divergence. Run `python reproduce.py --figures 1` to regenerate the saved values. [Numerical checks](research/results/theory-checks.json)

### Symbols

- $k$ — Gamma migration-age shape used for ALD.
- $k+1$ — Tract-age Gamma shape and the magnitude of the tract-survival exponent.
- $t_m,t_d$ — Mean time and width in generations.
- $s$ — Elapsed time from the earlier sample to the original sample.
