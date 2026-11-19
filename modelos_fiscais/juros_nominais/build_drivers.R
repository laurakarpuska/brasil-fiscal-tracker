#!/usr/bin/env Rscript
# Download observed monthly macro drivers directly from Banco Central SGS.
# Run from repository root: Rscript modelos_fiscais/juros_nominais/build_drivers.R
# Output: data/drivers_history.csv; never fabricate future observations.
root <- "modelos_fiscais/juros_nominais"
dir.create(file.path(root,"data"),recursive=TRUE,showWarnings=FALSE)
fetch <- function(id,start="01/01/2002",end=format(Sys.Date(),"%d/%m/%Y")) {
  from <- as.Date(start,"%d/%m/%Y"); to <- as.Date(end,"%d/%m/%Y")
  bounds <- seq(from,to,by="5 years")
  if(tail(bounds,1)<to) bounds <- c(bounds,to)
  chunks <- list()
  for(i in seq_len(length(bounds)-1)) {
    a <- bounds[i]; b <- if(i<length(bounds)-1) bounds[i+1]-1 else bounds[i+1]
    u <- sprintf("https://api.bcb.gov.br/dados/serie/bcdata.sgs.%d/dados?formato=csv&dataInicial=%s&dataFinal=%s",id,format(a,"%d/%m/%Y"),format(b,"%d/%m/%Y"))
    f <- tempfile(fileext=".csv")
    tryCatch(download.file(u,f,quiet=TRUE,mode="wb"),error=function(e) stop("SGS ",id,": ",conditionMessage(e)))
    x <- read.csv2(f,stringsAsFactors=FALSE); unlink(f)
    if(!all(c("data","valor") %in% names(x))) stop("Unexpected SGS schema ",id)
    if(nrow(x)) {
      x$month <- format(as.Date(x$data,"%d/%m/%Y"),"%Y-%m")
      x$value <- as.numeric(gsub(",",".",x$valor,fixed=TRUE))
      chunks[[length(chunks)+1]] <- x[,c("month","value")]
    }
  }
  if(!length(chunks)) stop("Empty SGS series ",id)
  z <- unique(do.call(rbind,chunks))
  if(anyNA(z$value)||anyDuplicated(z$month)) stop("Bad or duplicate values SGS ",id)
  z[order(z$month),]
}
ids <- c(selic_pct_pa=4189,ipca_12m_pct=13522,usdbrl=3696,
         nominal_gdp_12m_brl_mn=4382,interest_brl_mn=4616,
         interest_12m_pct_gdp_official=5760)
merged <- NULL
for(n in names(ids)) {
  x <- fetch(ids[[n]]); names(x)[2] <- n
  merged <- if(is.null(merged)) x else merge(merged,x,by="month",all=TRUE)
}
merged <- merged[order(merged$month),]
merged$nominal_gdp_12m_brl_bn <- merged$nominal_gdp_12m_brl_mn/1000
merged$interest_brl_bn <- merged$interest_brl_mn/1000
merged$interest_pct_gdp_annualized <- 1200*merged$interest_brl_mn/merged$nominal_gdp_12m_brl_mn
# Check official 12-month interest ratio against 12m sum of monthly flows.
merged$interest_12m_reconstructed <- NA_real_
for(i in seq_len(nrow(merged))) if(i>=12 && all(is.finite(merged$interest_brl_mn[(i-11):i])) && is.finite(merged$nominal_gdp_12m_brl_mn[i])) {
  merged$interest_12m_reconstructed[i] <- 100*sum(merged$interest_brl_mn[(i-11):i])/merged$nominal_gdp_12m_brl_mn[i]
}
merged$validation_gap_pp <- merged$interest_12m_reconstructed-merged$interest_12m_pct_gdp_official
hist <- merged[!is.na(merged$interest_brl_mn),]
required <- c("selic_pct_pa","ipca_12m_pct","usdbrl","nominal_gdp_12m_brl_bn","interest_brl_mn")
if(anyNA(hist[,required])) stop("Missing observed driver or interest; review BCB series and vintages")
write.csv(merged,file.path(root,"data","drivers_history.csv"),row.names=FALSE,na="")
cat("Saved ",nrow(merged)," observations. Last observed interest month: ",tail(hist$month,1),"\n",sep="")
gap <- abs(merged$validation_gap_pp)
cat("Median abs validation gap (pp): ",median(gap,na.rm=TRUE),"\n",sep="")
if(any(gap>0.15,na.rm=TRUE)) warning("Some SGS 5760 vs reconstructed gaps exceed 0.15pp; investigate before using")
