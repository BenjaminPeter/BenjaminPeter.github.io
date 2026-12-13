# Port the torus factor from scripts/get_induced_fst.R in the public workflow.
# The 500 km column is predicted conditionally on the rounded adjacent value.
S <- function(k) {
  integrand <- function(x) {
    theta <- pi * x
    16 * sin(k * theta)^2 / sqrt(4 * sin(theta)^2 * (1 + sin(theta)^2))
  }
  integrate(integrand, 0, 1, rel.tol=1e-11)$value
}
transform_fst <- function(p, ratio) 100 / (1 + (100 / p - 1) / ratio)
panels <- read.csv("data/panels.csv")
ratios <- sapply(c(1, 2, 4), S) / S(1)
steps <- unname(c("120"=4, "240"=2, "500"=1)[as.character(panels$resolution_km)])
ratio <- ratios[match(steps, c(1, 2, 4))]
adjacent <- panels$model_adjacent_percent
target <- panels$model_500km_percent
prediction <- transform_fst(adjacent, ratio)
lower <- transform_fst(adjacent - 0.005, ratio)
upper <- transform_fst(adjacent + 0.005, ratio)
consistent <- lower <= target + 0.005 & upper >= target - 0.005
stopifnot(all(prediction >= adjacent), abs(ratios[1] - 1) < 1e-12)
write.csv(data.frame(panel=panels$panel, steps, S_ratio=ratio,
                     published_adjacent_percent=adjacent, predicted_500km_percent=prediction,
                     lower_from_rounding=lower, upper_from_rounding=upper,
                     published_500km_percent=target, consistent_after_rounding=consistent),
          "outputs/table2-torus.csv", row.names=FALSE)
png("outputs/table2-torus.png", width=1150, height=640, res=145)
par(mar=c(4.5, 5, 3.5, 1.25))
x <- seq_len(nrow(panels))
plot(x, target, ylim=c(0, 1.55), pch=19, col="#006e76", xaxt="n",
     xlab="Analysis panel", ylab="Model-implied FST at ~500 km (%)",
     main="Supplementary Table 2 · Published and calculated")
axis(1, at=x, labels=panels$panel)
segments(x+0.13, lower, x+0.13, upper, col="#af4641", lwd=2)
points(x+0.13, prediction, col="#af4641", pch=18, cex=1.3)
legend("topleft", c("Published", "Calculated from adjacent-deme value"),
       col=c("#006e76", "#af4641"), pch=c(19, 18), bty="n")
invisible(dev.off())
