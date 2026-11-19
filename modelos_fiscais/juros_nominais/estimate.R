#!/usr/bin/env Rscript
# Baseline: BCB nominal interest accumulated over 12 months as % of GDP.
# Run from repo root: Rscript modelos_fiscais/juros_nominais/estimate.R modelos_fiscais/juros_nominais/drivers_monthly.csv
# Historical data: build_drivers.R; BCB SGS 5760; SGS 4616 for validation.
# Forecast data: this command does not fill hypothetical paths by itself.
args <- commandArgs(trailingOnly=TRUE)
if(length(args)!=1) stop("Usage: Rscript estimate.R drivers_monthly.csv")
macro <- read.csv(args[1],stringsAsFactors=FALSE)
needed <- c("month","selic_pct_pa","ipca_12m_pct","usdbrl","nominal_gdp_12m_brl_bn")
if(!all(needed %in% names(macro))) stop("Missing drivers")
macro$month <- substr(macro$month,1,7)
if(anyDuplicated(macro$month)) stop("Duplicate months in input")
macro <- macro[order(macro$month),]
bc <- read.csv("modelos_fiscais/juros_nominais/data/drivers_history.csv",stringsAsFactors=FALSE)
required <- c("month","interest_12m_pct_gdp_official","interest_12m_reconstructed","interest_brl_mn")
if(!all(required %in% names(bc))) stop("Run build_drivers.R to generate BCB histories")
df <- merge(macro,bc[,required],by="month",all.x=TRUE)
df <- df[order(df$month),]
# Source of truth is the official BCB trailing-12m / GDP indicator.
df$j12 <- df$interest_12m_pct_gdp_official
# Prefer 12-month average Selic vs spot rate for rolling interest.
roll_mean <- function(x,k) sapply(seq_along(x),function(i) if(i<k||anyNA(x[(i-k+1):i])) NA_real_ else mean(x[(i-k+1):i]))
df$selic_avg12 <- roll_mean(df$selic_pct_pa,12)
df$ipca_lag12 <- c(rep(NA_real_,12),head(df$ipca_12m_pct,-12))
df$fx_change12 <- c(rep(NA_real_,12),100*(log(df$usdbrl[-(1:12)])-log(head(df$usdbrl,-12))))
# Long differences reduce mechanical persistence of the overlapping 12m window.
df$dj12_yoy <- c(rep(NA_real_,12),diff(df$j12,lag=12))
df$selic_avg12_yoy <- c(rep(NA_real_,12),diff(df$selic_avg12,lag=12))
df$ipca_yoy_change <- c(rep(NA_real_,12),diff(df$ipca_12m_pct,lag=12))
df$fx_change12_lag <- c(NA_real_,head(df$fx_change12,-1))
df$selic_change_lag <- c(NA_real_,head(df$selic_avg12_yoy,-1))
df$ipca_change_lag <- c(NA_real_,head(df$ipca_yoy_change,-1))
sample <- subset(df,is.finite(dj12_yoy)&is.finite(selic_change_lag)&is.finite(ipca_change_lag)&is.finite(fx_change12_lag))
if(nrow(sample)<72) stop("Insufficient history for non-overlapping 12m changes")
# Level benchmark used solely for forecast-comparison context.
baseline <- lm(j12 ~ selic_avg12+ipca_12m_pct+fx_change12,data=subset(df,
  is.finite(j12)&is.finite(selic_avg12)&is.finite(ipca_12m_pct)&is.finite(fx_change12)))
model <- lm(dj12_yoy ~ selic_change_lag+ipca_change_lag+fx_change12_lag,data=sample)
outdir <- "modelos_fiscais/juros_nominais/results"
dir.create(outdir,recursive=TRUE,showWarnings=FALSE)
save_coefs <- function(fit,file) {
 z <- summary(fit)$coefficients
 write.csv(data.frame(term=rownames(z),estimate=z[,1],std_error=z[,2],
                     t_stat=z[,3],p_value=z[,4]),file,row.names=FALSE)
}
save_coefs(model,file.path(outdir,"betas_12m_change.csv"))
save_coefs(baseline,file.path(outdir,"betas_12m_level_benchmark.csv"))
write.csv(data.frame(month=sample$month,actual_change_pp=sample$dj12_yoy,
  fitted_change_pp=fitted(model),residual_pp=residuals(model)),
  file.path(outdir,"in_sample_12m_change.csv"),row.names=FALSE)
write.csv(data.frame(month=df$month,j12_bcb_pct_gdp=df$j12,
  j12_reconstructed_pct_gdp=df$interest_12m_reconstructed,
  selic_avg12_pct=df$selic_avg12,ipca_12m_pct=df$ipca_12m_pct,
  fx_change12_pct=df$fx_change12),
  file.path(outdir,"historical_12m.csv"),row.names=FALSE,na="")
write.csv(data.frame(model=c("YoY change in 12m NFSP interest/GDP","Level benchmark only"),
  n=c(nobs(model),nobs(baseline)),adjusted_R2=c(summary(model)$adj.r.squared,summary(baseline)$adj.r.squared),
  start=c(min(sample$month),min(df$month[is.finite(df$j12)&is.finite(df$selic_avg12)&is.finite(df$fx_change12)])),
  end=c(max(sample$month),max(df$month[is.finite(df$j12)&is.finite(df$selic_avg12)&is.finite(df$fx_change12)]))),
  file.path(outdir,"model_diagnostics.csv"),row.names=FALSE)
cat("TARGET: official BCB SGS 5760, nominal interest 12m/GDP.\n")
cat("Change model n=",nobs(model)," adj R2=",round(summary(model)$adj.r.squared,3),"\n",sep="")
cat("Level benchmark n=",nobs(baseline)," adj R2=",round(summary(baseline)$adj.r.squared,3),"\n",sep="")
cat("Coefficients are descriptive, not causal. Errors are autocorrelated due to overlapping 12m windows.\n")
cat("No 2027-28 forecast without verified full monthly macro scenarios and out-of-sample tests.\n")
