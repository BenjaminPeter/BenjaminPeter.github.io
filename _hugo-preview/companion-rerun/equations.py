"""Selected derivations, with native MathML and manuscript locators."""

EQUATIONS = {
    "peter2010": [
        ("size", "Exponential size change", "Models, p. 4650", "psc", 3, "sampling",
         "<mi>N</mi><mo>(</mo><mi>u</mi><mo>)</mo><mo>=</mo><msub><mi>N</mi><mn>0</mn></msub><msup><mi>a</mi><mfrac><mi>u</mi><mi>t</mi></mfrac></msup>",
         "This editorial interpolation sets N(0) = N₀ and N(t) = aN₀. A constant slope on the logarithmic scale makes the change exponential. A ratio a greater than 1 means the population was bigger in the past.",
         "u and t in generations before sampling, N in population-size units, a = N₁/N₀. The expression applies for 0 ≤ u ≤ t."),
        ("odds", "Posterior odds and calibration", "Model comparison, p. 4652", "bayes-factors", 5, "calibration",
         "<mi>P</mi><mo>(</mo><mi>error</mi><mo>∣</mo><mi>s</mi><mo>)</mo><mo>=</mo><mfrac><mn>1</mn><mrow><mn>1</mn><mo>+</mo><mi>O</mi></mrow></mfrac>",
         "Once model 1 has been selected, its conditional error probability is the posterior probability of model 2. Divide both probabilities by the probability of model 2 to obtain the expression. The paper treats its Bayes factor as odds under equal prior odds.",
         "s is the observed summary vector and O is the posterior odds of model 1 against model 2. In simulation, assess calibration against known generating models."),
    ],
    "fstats-peter2016": [
        ("drift-definition", "Squared difference measures drift", "Eq. 1", "drift", 4, "drift",
         "<msub><mi>F</mi><mn>2</mn></msub><mo>(</mo><mi>A</mi><mo>,</mo><mi>B</mi><mo>)</mo><mo>=</mo><mi>E</mi><mo>[</mo><msup><mrow><mo>(</mo><msub><mi>p</mi><mi>A</mi></msub><mo>−</mo><msub><mi>p</mi><mi>B</mi></msub><mo>)</mo></mrow><mn>2</mn></msup><mo>]</mo>",
         "Square the frequency difference so positive and negative changes both contribute. In a drift-only descendant model, conditional mean frequency equals ancestral frequency. The cross term with the ancestral frequency therefore vanishes, leaving the increase in variance used in Eq. 2.",
         "A and B are population labels, p is an allele frequency, and E averages over the evolutionary process."),
        ("three-point", "Recovering the three-population contrast", "Eq. 20b", "paths", 8, "admixture",
         "<msub><mi>F</mi><mn>3</mn></msub><mo>(</mo><mi>A</mi><mo>;</mo><mi>B</mi><mo>,</mo><mi>C</mi><mo>)</mo><mo>=</mo><mfrac><mrow><msub><mi>F</mi><mn>2</mn></msub><mo>(</mo><mi>A</mi><mo>,</mo><mi>B</mi><mo>)</mo><mo>+</mo><msub><mi>F</mi><mn>2</mn></msub><mo>(</mo><mi>A</mi><mo>,</mo><mi>C</mi><mo>)</mo><mo>−</mo><msub><mi>F</mi><mn>2</mn></msub><mo>(</mo><mi>B</mi><mo>,</mo><mi>C</mi><mo>)</mo></mrow><mn>2</mn></mfrac>",
         "Expand the three squares. The terms reduce to twice the product of the A–B and A–C frequency differences. On an additive three-tip tree the branch shared by both paths contributes positively. Under a pulse, different ancestry paths can give an opposing overlap.",
         "A is the tested population. B and C are references. The contrasts are in squared allele-frequency units."),
        ("quartet-contrast", "Quartet symmetry as a distance difference", "Eq. 24b", "mixture", 9, "quartet",
         "<mn>2</mn><msub><mi>F</mi><mn>4</mn></msub><mo>=</mo><msub><mi>F</mi><mn>2</mn></msub><mo>(</mo><mi>A</mi><mo>,</mo><mi>D</mi><mo>)</mo><mo>+</mo><msub><mi>F</mi><mn>2</mn></msub><mo>(</mo><mi>B</mi><mo>,</mo><mi>C</mi><mo>)</mo><mo>−</mo><msub><mi>F</mi><mn>2</mn></msub><mo>(</mo><mi>A</mi><mo>,</mo><mi>C</mi><mo>)</mo><mo>−</mo><msub><mi>F</mi><mn>2</mn></msub><mo>(</mo><mi>B</mi><mo>,</mo><mi>D</mi><mo>)</mo>",
         "The difference of sums cancels each terminal contribution on an additive tree. The AB|CD split also cancels the internal contribution. The other two splits give equal-magnitude, opposite-signed coefficients.",
         "F₄ is ordered (A, B; C, D). Swapping one pair reverses its sign."),
    ],
    "peter2019": [
        ("torus", "Converting adjacent-deme differentiation to a longer distance", "Supplementary Table 2 audit", "methods-15-3", None, "fit",
         "<msub><mi>p</mi><mi>d</mi></msub><mo>=</mo><mfrac><mn>1</mn><mrow><mn>1</mn><mo>+</mo><mo>(</mo><mn>1</mn><mo>/</mo><msub><mi>p</mi><mn>1</mn></msub><mo>−</mo><mn>1</mn><mo>)</mo><mo>/</mo><mi>r</mi></mrow></mfrac>",
         "In the equilibrium torus model the inverse odds of differentiation are inversely proportional to the distance integral. Take their ratio at the two separations to cancel the common migration multiplier. The archived check starts from the printed adjacent-deme numbers and carries their rounding.",
         "p₁ and p_d are FST expressed as fractions. r = S(d)/S(1) is the dimensionless ratio of torus integrals. This editorial derivation audits the published conversion."),
    ],
    "iasi2021": [
        ("gamma-decay", "Averaging over migration ages", "Eq. 20 (normalized)", "sec11-10", 5, "decay",
         "<mfrac><mi>C</mi><mi>A</mi></mfrac><mo>=</mo><mi>E</mi><mo>[</mo><msup><mi>e</mi><mrow><mo>−</mo><mi>r</mi><mi>T</mi></mrow></msup><mo>]</mo><mo>=</mo><msup><mrow><mo>(</mo><mn>1</mn><mo>+</mo><mi>r</mi><mi>θ</mi><mo>)</mo></mrow><mrow><mo>−</mo><mi>k</mi></mrow></msup>",
         "At a fixed age T the pulse gives exponential decay with distance. Multiply that exponential by the Gamma density and integrate over T. The original rate 1/θ becomes 1/θ + r, giving the ratio of normalizations raised to k. The expression isolates the signal above the fitted background.",
         "C is ancestry covariance above background, A is its amplitude, r is distance in morgans, θ is scale in generations, and k is dimensionless Gamma shape."),
        ("curvature", "Initial slope and curvature carry different information", "Editorial consequence of Eq. 20", "sec11-10", 5, "power",
         "<mi>log</mi><mo>(</mo><mi>C</mi><mo>/</mo><mi>A</mi><mo>)</mo><mo>=</mo><mo>−</mo><mi>E</mi><mo>[</mo><mi>T</mi><mo>]</mo><mi>r</mi><mo>+</mo><mfrac><mrow><mi>Var</mi><mo>(</mo><mi>T</mi><mo>)</mo></mrow><mn>2</mn></mfrac><msup><mi>r</mi><mn>2</mn></msup><mo>+</mo><mi>O</mi><mo>(</mo><msup><mi>r</mi><mn>3</mn></msup><mo>)</mo>",
         "Expanding the logarithm of the Gamma transform around zero distance gives a linear term from the mean age and a quadratic term from the age variance. Distinguishing many widths requires measuring curvature in addition to the slope.",
         "r is in morgans. E[T] = kθ and Var(T) = kθ². This is a local expansion near zero genetic distance."),
    ],
}
