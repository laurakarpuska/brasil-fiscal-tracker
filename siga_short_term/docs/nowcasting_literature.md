# Literature and model roadmap

## Fiscal data
- IMF (2017), Nowcashing: Using Daily Fiscal Data for Real-Time Macroeconomic Analysis, WP/17/227. Daily fiscal flows, calendar and reporting noise. Not a direct monthly primary nowcast.

## Mixed frequency and news
- Giannone, Reichlin and Small (2008), Nowcasting: The Real-Time Informational Content of Macroeconomic Data, Journal of Monetary Economics 55, 665–676.
- Bańbura, Giannone, Modugno and Reichlin (2013), Now-Casting and the Real-Time Data Flow, Handbook of Economic Forecasting 2.
- Foroni, Marcellino and Schumacher (2015), Unrestricted Mixed Data Sampling (MIDAS): MIDAS regressions with unrestricted lag polynomials, Journal of the Royal Statistical Society A 178, 57–82.
- Jardet and Meunier, Nowcasting World GDP Growth with High-Frequency Data, Banque de France WP 788.
- New York Fed Staff Nowcast 2.0 (2023): https://www.newyorkfed.org/research/policy/nowcast

## Implementation
Bridge: aggregate weekly increments; U-MIDAS: separate coefficients by observed week; state: Gaussian conditioning on latent monthly surprise, with correlated measurement errors. Static monthly state, not full dynamic Kalman model. Fixed 7-day bins, no holiday alignment. Seasonal baseline frozen at t-2; normalized weekly innovations relative to prior median. Minimum 12 training pairs, six months for feature construction. No future weeks used. Revenue only, revised launch dates, exploratory 2025–26 evaluation previously inspected, not independent holdout. Tiny fixed ridge for numerical stability; state covariance diagonal regularization. Report MAE, RMSE, surprise correlation and directional accuracy, plot level and surprise. Robust state extension and true vintage evaluation pending. Bibliography is a working reading list from prior discussion, not a fresh full-text verification.
