let
    Source = Csv.Document(Web.Contents("https://raw.githubusercontent.com/krishkal-crypto/Data-Analytics-Portfolio/main/ecommerce/data/public-mart.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Mart = Table.TransformColumnTypes(Headers, {{"period", type text}, {"segment", type text}, {"sales_invoices", Int64.Type}, {"valid_lines", Int64.Type}, {"net_gbp", type number}, {"sales_gbp", type number}, {"cancellation_gbp", type number}, {"mom_net_pct", type number}}, "en-US"),
    Output = Table.AddColumn(Mart, "Month Date", each Date.FromText([period] & "-01", [Format="yyyy-MM-dd"]), type date)
in
    Output
