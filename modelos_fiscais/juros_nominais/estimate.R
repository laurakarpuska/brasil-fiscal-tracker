#!/usr/bin/env Rscript
# Empirical bridge for Brazilian consolidated nominal interest.
# Run: Rscript modelos_fiscais/juros_nominais/estimate.R drivers_monthly.csv
# Drivers CSV: month,selic_pct_pa,ipca_12m_pct,usdbrl,nominal_gdp_12m_brl_bn
# Optional: share_floating,share_ipca,share_fixed,share_fx,swap_result_brl_bn
# Uses official BCB SGS 4616 (monthly interest in R$ million).
# A predictive reduced-form, NOT the contractual DPF cost nor causal betas.
args <- commandArgs(trailingOnly=TRUE)
if(length(args)<1) stop("Pass drivers_monthly.csv (historical and 2027-28 forecast)")
input <- read.csv(args[1],stringsAsFactors=FALSE)
required <- c("month","selic_pct_pa","ipca_12m_pct","usdbrl","nominal_gdp_12m_brl_bn")
if(!all(required %in% names(input))) stop("Missing required columns: ",paste(setdiff(required,names(input)),collapse=","))
input$month <- as.Date(paste0(substr(input$month,1,7),"-01"))
if(anyDuplicated(input$month)) stop("Duplicate months")
input <- input[order(input$month),]
fetch_sgs <- function(code,first,last) {
  dates <- seq(as.Date(format(first,"%Y-%m-01")),as.Date(format(last,"%Y-%m-01")),by="6 months")
  dates <- unique(c(dates,last+1))
  out <- list()
  for(i in seq_len(length(dates)-1)) {
    st <- dates[i]; en <- min(last,dates[i+1]-1)
    url <- sprintf("https://api.bcb.gov.br/dados/serie/bcdata.sgs.%s/dados?formato=csv&dataInicial=%s&dataFinal=%s",
      code,format(st,"%d/%m/%Y"),format(en,"%d/%m/%Y"))
    tmp <- tempfile(fileext=".csv")
    download.file(url,tmp,mode="wb",quiet=TRUE)
    dat <- read.csv2(tmp,stringsAsFactors=FALSE)
    unlink(tmp)
    if(nrow(dat)) {
      dat$month <- as.Date(paste0(format(as.Date(dat$data,"%d/%m/%Y"),"%Y-%m"),"-01"))
      dat$value <- as.numeric(gsub(",",".",dat$valor,fixed=TRUE))
      out[[length(out)+1]] <- dat[,c("month","value")]
    }
  }
  unique(do.call(rbind,out))
}
today <- Sys.Date()
actual <- fetch_sgs(4616,as.Date("2002-01-01"),today)
names(actual)[2] <- "interest_brl_mn"
df <- merge(input,actual,by="month",all.x=TRUE)
df$interest_pct_gdp_annualized <- 12*(df$interest_brl_mn/1000)/df$nominal_gdp_12m_brl_bn*100
# This target is annualized monthly flow/GDP; seasonal dummies are essential.
df$fx_mom_pct <- c(NA,100*diff(log(df$usdbrl)))
df$selic_lag <- c(NA,head(df$selic_pct_pa,-1))
df$ipca_lag <- c(NA,head(df$ipca_12m_pct,-1))
df$fx_lag <- c(NA,head(df$fx_mom_pct,-1))
df$month_factor <- factor(as.integer(format(df$month,"%m")),levels=1:12)
df$interest_lag <- c(NA,head(df$interest_pct_gdp_annualized,-1))
# Avoid fitting on forecast rows or on incomplete observations.
sample <- subset(df,!is.na(interest_pct_gdp_annualized)&!is.na(selic_lag)&
                  !is.na(ipca_lag)&!is.na(fx_lag)&!is.na(interest_lag))
if(nrow(sample)<72) stop("Need at least 72 fully observed historical months; no synthetic betas")
model <- lm(interest_pct_gdp_annualized ~ interest_lag+selic_lag+ipca_lag+
              fx_lag+month_factor,data=sample)
if(any(!is.finite(coef(model)))) stop("Singular regression: check driver coverage")
outdir <- "modelos_fiscais/juros_nominais/results"
dir.create(outdir,recursive=TRUE,showWarnings=FALSE)
co <- summary(model)$coefficients
write.csv(data.frame(term=rownames(co),estimate=co[,1],std_error=co[,2],
                     t_stat=co[,3],p_value=co[,4],row.names=NULL),
          file.path(outdir,"betas.csv"),row.names=FALSE)
write.csv(data.frame(month=sample$month,actual=sample$interest_pct_gdp_annualized,
                     fitted=fitted(model),residual=residuals(model)),
          file.path(outdir,"in_sample.csv"),row.names=FALSE)
# Recursive forecasts use supplied macro assumptions and lagged predicted interest.
df$predicted <- NA_real_
last <- tail(which(!is.na(df$interest_pct_gdp_annualized)),1)
if(length(last)==0) stop("No observed target")
if(last < nrow(df)) for(i in seq.int(last+1,nrow(df))) {
  if(i<=1) next
  df$interest_lag[i] <- if(i-1==last) df$interest_pct_gdp_annualized[i-1] else df$predicted[i-1]
  if(anyNA(df[i,c("selic_lag","ipca_lag","fx_lag","interest_lag")])) stop("Missing forecast driver at ",df$month[i])
  df$predicted[i] <- predict(model,newdata=df[i,,drop=FALSE])
}
write.csv(df[,c("month","interest_brl_mn","interest_pct_gdp_annualized",
                 "predicted","selic_pct_pa","ipca_12m_pct","usdbrl","nominal_gdp_12m_brl_bn")],
          file.path(outdir,"monthly_projection.csv"),row.names=FALSE)
cat("Sample:",nrow(sample),"months; adj R2:",round(summary(model)$adj.r.squared,3),"\n")
cat("IMPORTANT: compare against BCB SGS 5760 12m/GDP, out-of-sample tests, swap and debt-stock effects before using as house forecast.\n")
