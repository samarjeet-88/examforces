-- migrate:up

UPDATE topics
SET slug = 'prob', name = 'Probability and Statistics'
WHERE exam = 'GATE_CS' AND slug = 'em-probability-stats';

UPDATE topics
SET slug = 'la', name = 'Linear Algebra'
WHERE exam = 'GATE_CS' AND slug = 'em-linear-algebra';

UPDATE topics
SET slug = 'calc', name = 'Calculus and Optimization'
WHERE exam = 'GATE_CS' AND slug = 'em-calculus';

-- migrate:down

UPDATE topics
SET slug = 'em-probability-stats', name = 'Probability and Statistics: Distributions, Expectation, Variance and Bayes Theorem'
WHERE exam = 'GATE_CS' AND slug = 'prob';

UPDATE topics
SET slug = 'em-linear-algebra', name = 'Linear Algebra: Matrices, Determinants, Systems, Eigenvalues and LU Decomposition'
WHERE exam = 'GATE_CS' AND slug = 'la';

UPDATE topics
SET slug = 'em-calculus', name = 'Calculus: Limits, Continuity, Differentiability, Maxima/Minima and Integration'
WHERE exam = 'GATE_CS' AND slug = 'calc';

