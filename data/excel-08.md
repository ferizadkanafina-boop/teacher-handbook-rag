# Inventory spreadsheet design

Fictional Riverside Demo School handbook. Document EXCEL-08.

In a Riverside Demo School inventory activity, create columns for Item ID, Item Name, Category, Opening Stock, Stock In, Stock Out, Reorder Level, and Current Stock. Current Stock equals Opening Stock plus Stock In minus Stock Out. If Opening Stock is in D2, Stock In in E2, and Stock Out in F2, enter =D2+E2-F2 in H2. For example, opening stock 20, stock in 5, and stock out 8 gives current stock 17. Use unique item identifiers, consistent category values, and nonnegative numeric validation for quantities. Add a reorder flag when Current Stock is less than or equal to Reorder Level. If Current Stock is H2 and Reorder Level is G2, the condition is H2<=G2. Test zero stock, an exact reorder threshold, and a normal stock level. Keep formula cells protected where appropriate and document every assumption.
