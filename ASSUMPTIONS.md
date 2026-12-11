# Assumptions

1. **Duplicate pincodes:** Pincode 411001 appears twice with different COD permissions. I decided to use the more restrictive record because it is better to reject COD than incorrectly promise COD to a customer.
2. **Missing COD limit:** For pincode 411045, COD is enabled, but the maximum COD amount is missing. I decided not to allow COD because the maximum permitted amount is unknown. Delivery will still be available if the pincode is serviceable.
3. **Delivery availability:** Pincodes 560023 and 560999 have COD enabled even though delivery is unavailable. I decided to check serviceability first because COD is not possible if the order cannot be delivered.
4. **COD permission:** Pincode 560014 has a maximum COD amount of Rs. 25,000, but COD is disabled. I decided to give priority to the COD permission because having an amount limit does not necessarily mean COD is currently available.
5. **Maximum COD amount:** For pincode 560020, the maximum COD amount is Rs. 5,000. I decided to allow COD when the order amount is exactly Rs. 5,000 because the maximum limit is inclusive.
6. **Unknown pincodes:** Pincode 560034 is not present in the dataset. For such pincodes, I decided to return serviceability as false with a reason stating that the pincode is not available in the dataset.
7. **Input validation:** A valid pincode must contain exactly six digits. Invalid pincodes, negative amounts and non-numeric amounts will return a validation error.
8. **Zero COD amount:** I decided to treat zero as an invalid COD amount because COD requires a positive amount to be collected at the time of delivery.
9. **Missing inputs:** If either the pincode or COD amount is missing, I decided to return a validation error rather than assume a default value.
10. **Amount exceeding COD limit:** If the order amount exceeds the maximum COD limit, I decided to reject only COD while keeping delivery available. This allows the customer to choose another payment method.
