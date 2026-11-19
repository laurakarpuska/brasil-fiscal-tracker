#!/usr/bin/env Rscript
# 12-month nominal NFSP interest as % of GDP (official BCB SGS 5760).
# Run from repository root after build_drivers.R.
args <- commandArgs(trailingOnly=TRUE)
input_file <- if(length(args)) args[1] else "modelos_fiscais/juros_nominais/data/drivers_history.csv"
x <- read.csv(input_file,stringsAsFactors=FALSE)
needed <- c("month","interest_12m_pct_gdp_official","selic_pct_pa","ipca_12m_pct","usdbrl")
if(!all(needed %in% names(x))) stop("Missing fields: ",paste(setdiff(needed,names(x)),collapse=","))
x <- x[order(x$month),]
if(anyDuplicated(x$month)) stop("Duplicate months")
dates <- as.Date(paste0(x$month,"-01"))
if(anyNA(dates)) stop("Malformed month")
if(any(diff(as.integer(format(dates,"%Y"))*12+as.integer(format(dates,"%m")))!=1)) stop("Missing months")
roll12 <- function(v) {
  z <- rep(NA_real_,length(v))
  for(i in seq_along(v)) if(i>=12 && all(is.finite(v[(i-11):i])))
    z[i] <- mean(v[(i-11):i])
  z
}
x$y <- x$interest_12m_pct_gdp_official
x$selic_mean12 <- roll12(x$selic_pct_pa)
x$ipca_mean12 <- roll12(x$ipca_12m_pct)
x$fx_change12 <- c(rep(NA_real_,12),100*log(x$usdbrl[13:nrow(x)]/x$usdbrl[1:(nrow(x)-12)]))
x$y_lag12 <- c(rep(NA_real_,12),head(x$y,-12))
v <- c("y","y_lag12","selic_mean12","ipca_mean12","fx_change12")
d <- x[complete.cases(x[,v]),]
if(nrow(d)<100) stop("Insufficient historical overlap")
formula <- y ~ y_lag12 + selic_mean12 + ipca_mean12 + fx_change12
model <- lm(formula,data=d)
# Newey-West HAC covariance with 11 monthly lags for overlapping 12m windows.
nw11 <- function(m,L=11) {
  X <- model.matrix(m); e <- residuals(m); n <- nrow(X); k <- ncol(X)
  meat <- crossprod(X*as.vector(e))
  for(l in seq_len(min(L,n-1))) {
    A <- X[(l+1):n,,drop=FALSE]*as.vector(e[(l+1):n])
    B <- X[1:(n-l),,drop=FALSE]*as.vector(e[1:(n-l)])
    q <- crossprod(A,B); w <- 1-l/(L+1)
    meat <- meat+w*(q+t(q))
  }
  inv <- solve(crossprod(X))
  V <- n/(n-k)*inv%*%meat%*%inv
  sqrt(pmax(0,diag(V)))
}
outdir <- "modelos_fiscais/juros_nominais/results/rolling12"
dir.create(outdir,recursive=TRUE,showWarnings=FALSE)
beta <- coef(model); se <- nw11(model)
co <- data.frame(term=names(beta),estimate=unname(beta),se_hac11=as.vector(se),
                 t_hac11=as.vector(beta/se),units=c("pp","pp/pp","pp per 1 pp Selic","pp per 1 pp IPCA","pp per 1% log FX move"))
write.csv(co,file.path(outdir,"betas_hac11.csv"),row.names=FALSE)
write.csv(data.frame(month=d$month,actual=d$y,fitted=fitted(model),
                     residual=residuals(model),selic_mean12=d$selic_mean12,
                     ipca_mean12=d$ipca_mean12,fx_change12=d$fx_change12),
          file.path(outdir,"fitted_12m.csv"),row.names=FALSE)
# Hold out final 36 months; conditional on actual contemporaneous macro and y_lag12.
# This is NOT a real-time forecast: no vintages or forecast macro paths are supplied.
h <- 36
train <- head(d,nrow(d)-h)
test <- tail(d,h)
mtrain <- lm(formula,data=train)
pred <- as.numeric(predict(mtrain,newdata=test))
baseline <- test$y_lag12
rmse <- function(v) sqrt(mean(v^2))
metrics <- data.frame(metric=c("n","start_month","end_month","adjusted_r2",
                                "train_end","holdout_start","holdout_end",
                                "conditional_holdout_rmse_pp","lag12_baseline_rmse_pp",
                                "median_absolute_official_reconstruction_gap_pp"),
                      value=c(nrow(d),head(d$month,1),tail(d$month,1),
                              summary(model)$adj.r.squared,tail(train$month,1),
                              head(test$month,1),tail(test$month,1),
                              rmse(test$y-pred),rmse(test$y-baseline),
                              median(abs(x$validation_gap_pp),na.rm=TRUE)))
write.csv(metrics,file.path(outdir,"diagnostics.csv"),row.names=FALSE)
write.csv(data.frame(month=test$month,actual=test$y,pred_conditional=pred,
                     baseline_lag12=baseline),
          file.path(outdir,"holdout_conditional.csv"),row.names=FALSE)
cat("Dependent variable: official NFSP 12m interest/GDP (SGS 5760)\n")
cat("N:",nrow(d)," adjR2:",round(summary(model)$adj.r.squared,3),"\n")
cat("Conditional 36m holdout RMSE:",round(rmse(test$y-pred),3),
    " vs lag12:",round(rmse(test$y-baseline),3),"\n")
cat("Monthly observations of a 12m moving sum overlap. HAC(11) SE; non-causal coefficients.\n")
