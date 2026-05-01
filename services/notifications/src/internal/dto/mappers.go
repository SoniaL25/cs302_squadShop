package dto

import (
	"encoding/json"
	"fmt"
	"notification-service/src/internal/domain"
)

// Deposit
func MapJSONToDeposit(jsonBody []byte) (*domain.Deposit, error) {
	var deposit = domain.Deposit{}
	err := json.Unmarshal(jsonBody, &deposit)
	if err != nil {
		return nil, fmt.Errorf("invalid JSON format for deposit: %w", err)
	}
	return &deposit, nil
}

// Leave group
func MapJSONToLeaveGroup(jsonBody []byte) (*domain.LeaveGroup, error) {
	var leave = domain.LeaveGroup{}
	err := json.Unmarshal(jsonBody, &leave)
	if err != nil {
		return nil, fmt.Errorf("invalid JSON format for leave group: %w", err)
	}
	return &leave, nil
}

// Delivery fail
func MapJSONToDeliveryFail(jsonBody []byte) (*domain.DeliveryFail, error) {
	var fail = domain.DeliveryFail{}
	err := json.Unmarshal(jsonBody, &fail)
	if err != nil {
		return nil, fmt.Errorf("invalid JSON format for delivery fail: %w", err)
	}
	return &fail, nil
}

// Delivery success
func MapJSONToDeliverySuccess(jsonBody []byte) (*domain.DeliverySuccess, error) {
	var success = domain.DeliverySuccess{}
	err := json.Unmarshal(jsonBody, &success)
	if err != nil {
		return nil, fmt.Errorf("invalid JSON format for delivery success: %w", err)
	}
	return &success, nil
}

// Transaction fail
func MapJSONToTransactionFail(jsonBody []byte) (*domain.TransactionFail, error) {
	var fail = domain.TransactionFail{}
	err := json.Unmarshal(jsonBody, &fail)
	if err != nil {
		return nil, fmt.Errorf("invalid JSON format for transaction fail: %w", err)
	}
	return &fail, nil
}
