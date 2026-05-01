package service_test

import (
	"encoding/json"
	"notification-service/src/internal/domain"
	"notification-service/src/internal/service"
	"notification-service/src/pkg"
	"testing"

	"github.com/stretchr/testify/assert"
)

func TestDeliverySuccessService_HappyPath(t *testing.T) {
	mockEmailer := &pkg.MockEmailer{}
	svc := service.DeliverySuccessService{Emailer: mockEmailer}

	success := domain.DeliverySuccess{
		Amount:        50.0,
		ReceiverEmail: "alice@example.com",
		ReceiverName:  "Alice",
		OrderID:       "order123",
		ProductName:   "Laptop",
	}
	body, _ := json.Marshal(success)

	svc.SendDeliverySuccessNotification(body)

	assert.Equal(t, 1, len(mockEmailer.FunctionsCalled))
	assert.Equal(t, "SendDeliverySuccessNotification", mockEmailer.FunctionsCalled[0].FunctionName)
}

func TestDeliverySuccessService_InvalidJSON(t *testing.T) {
	mockEmailer := &pkg.MockEmailer{}
	svc := service.DeliverySuccessService{Emailer: mockEmailer}

	body := []byte("{invalid-json}")

	svc.SendDeliverySuccessNotification(body)

	assert.Equal(t, 0, len(mockEmailer.FunctionsCalled))
}

func TestDeliverySuccessService_MissingFields(t *testing.T) {
	mockEmailer := &pkg.MockEmailer{}
	svc := service.DeliverySuccessService{Emailer: mockEmailer}

	success := domain.DeliverySuccess{
		Amount: 50.0,
		// Missing ReceiverEmail and ReceiverName
	}
	body, _ := json.Marshal(success)

	svc.SendDeliverySuccessNotification(body)

	assert.Equal(t, 0, len(mockEmailer.FunctionsCalled))
}
