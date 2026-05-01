package service_test

import (
	"encoding/json"
	"notification-service/src/internal/domain"
	"notification-service/src/internal/service"
	"notification-service/src/pkg"
	"testing"

	"github.com/stretchr/testify/assert"
)

func TestDeliveryFailService_HappyPath(t *testing.T) {
	mockEmailer := &pkg.MockEmailer{}
	svc := service.DeliveryFailService{Emailer: mockEmailer}

	fail := domain.DeliveryFail{
		RefundAmount:  100.0,
		ReceiverEmail: "bob@example.com",
		ReceiverName:  "Bob",
		ProductName:   "Gaming Mouse",
	}
	body, _ := json.Marshal(fail)

	svc.SendDeliveryFailNotification(body)

	assert.Equal(t, 1, len(mockEmailer.FunctionsCalled))
	assert.Equal(t, "SendDeliveryFailNotification", mockEmailer.FunctionsCalled[0].FunctionName)
}

func TestDeliveryFailService_InvalidJSON(t *testing.T) {
	mockEmailer := &pkg.MockEmailer{}
	svc := service.DeliveryFailService{Emailer: mockEmailer}

	body := []byte("{invalid-json}")

	svc.SendDeliveryFailNotification(body)

	assert.Equal(t, 0, len(mockEmailer.FunctionsCalled))
}

func TestDeliveryFailService_MissingFields(t *testing.T) {
	mockEmailer := &pkg.MockEmailer{}
	svc := service.DeliveryFailService{Emailer: mockEmailer}

	fail := domain.DeliveryFail{
		RefundAmount: 100.0,
		// Missing ReceiverEmail and ReceiverName
	}
	body, _ := json.Marshal(fail)

	svc.SendDeliveryFailNotification(body)

	assert.Equal(t, 0, len(mockEmailer.FunctionsCalled))
}
