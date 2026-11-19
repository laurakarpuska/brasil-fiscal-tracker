#!/usr/bin/env Rscript
args <- commandArgs(trailingOnly=TRUE)
if(length(args)!=1) stop("Supply one drivers CSV path")
d <- read.csv(args[1],stringsAsFactors=FALSE)
needed <- c("month","selic_pct_pa","ipca_12m_pct","usdbrl","nominal_gdp_12m_brl_bn")
if(!all(needed %in% names(d))) stop("Missing: ",paste(setdiff(needed,names(d)),collapse=", "))
if(anyDuplicated(d$month)) stop("Duplicate months")
date <- as.Date(paste0(d$month,"-01"))
if(anyNA(date) || is.unsorted(date,strictly=TRUE)) stop("Invalid or unordered months")
for(n in needed[-1]) {
  d[[n]] <- suppressWarnings(as.numeric(d[[n]]))
  if(any(!is.finite(d[[n]]))) stop("Missing/non-numeric driver: ",n)
}
if(any(d$usdbrl<=0 | d$nominal_gdp_12m_brl_bn<=0)) stop("Invalid GDP or FX")
if(nrow(d)<96) stop("Need >=96 months for estimation and backtesting")
cat("Validated",nrow(d),"rows\n")
