package com.gb.payment.service.escrow;

// import com.fasterxml.jackson.annotation.JsonProperty;
import com.gb.payment.config.EscrowProperties;
import com.gb.payment.dto.PaymentRequestDTO;
import com.gb.payment.dto.PaymentRequestDTO.*;
import com.gb.payment.service.grpc.Address;
import com.gb.payment.enums.TransactionType;

import lombok.AllArgsConstructor;
import lombok.extern.slf4j.Slf4j;

// import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;
import java.util.List;

@Slf4j
@Component
@AllArgsConstructor
public class EscrowRequestBuilder {

        private final EscrowProperties props;

        public PaymentRequestDTO buildPaymentRequestDTO(
                        TransactionType transType,
                        Long groupId,
                        String buyerEmail,
                        String sellerEmail,
                        String currency,
                        String itemName,
                        double amount,
                        Address address) {


                // Build buyer address
                EscrowAddress addr = buildAddress(address.getLine1(), address.getCity(), address.getState(), address.getCountry(), address.getPostCode());

                // List out party members
                List<Party> parties = List.of(
                                new Party("buyer", buyerEmail, addr, true, true, false),
                                new Party("seller", sellerEmail, null, true, true, false),
                                new Party("broker", props.getEmail(), null, true, false, true));

                // Build items
                List<Fee> fees = List.of(new Fee("escrow", buyerEmail, 1.0));
                List<Item> items = createItemsForTransactionType(
                                transType, groupId, buyerEmail, sellerEmail, itemName, amount, fees);

                return new PaymentRequestDTO(
                                currency,
                                String.format("%s for group buy %d", transType.toString(), groupId),
                                // String.format("GB%c%d", transType.toString().charAt(0), groupId),
                                items,
                                parties);
        }

        /* ============ HELPER METHODS ============ */
        private List<Item> createItemsForTransactionType(
                        TransactionType transType,
                        Long groupId,
                        String buyerEmail,
                        String sellerEmail,
                        String itemName,
                        double amount,
                        List<Fee> fees) {

                String description = String.format("%s for group buy %d", transType.toString(), groupId);

                List<ScheduleItem> schedule = List.of(
                                new ScheduleItem(amount, buyerEmail, sellerEmail));

                return List.of(new Item(itemName, description, "general_merchandise", schedule, 86400L, fees)); // 86400 seconds = 1 day inspection period
        }

        private EscrowAddress buildAddress(String line1, String city, String state, String country, String postCode) {
                return new EscrowAddress(line1, city, state, country, postCode);
        }

}