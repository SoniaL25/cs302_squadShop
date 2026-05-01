package service_test

import (
	"encoding/json"
	"notification-service/src/internal/domain"
	"notification-service/src/internal/service"
	"notification-service/src/pkg"
	"testing"

	"github.com/stretchr/testify/assert"
)

func TestDepositService_HappyPath(t *testing.T) {
	mockEmailer := &pkg.MockEmailer{}
	svc := service.DepositService{Emailer: mockEmailer}

	deposit := domain.Deposit{
		Amount:        20.0,
		ReceiverEmail: "eve@example.com",
		ReceiverName:  "Eve",
		ProductName:   "Book",
	}
	body, _ := json.Marshal(deposit)

	svc.SendDepositNotification(body)

	assert.Equal(t, 1, len(mockEmailer.FunctionsCalled))
	assert.Equal(t, "SendDepositNotification", mockEmailer.FunctionsCalled[0].FunctionName)
}

func TestDepositService_InvalidJSON(t *testing.T) {
	mockEmailer := &pkg.MockEmailer{}
	svc := service.DepositService{Emailer: mockEmailer}

	body := []byte("{invalid-json}")

	svc.SendDepositNotification(body)

	assert.Equal(t, 0, len(mockEmailer.FunctionsCalled))
}

func TestDepositService_MissingFields(t *testing.T) {
	mockEmailer := &pkg.MockEmailer{}
	svc := service.DepositService{Emailer: mockEmailer}

	deposit := domain.Deposit{
		Amount: 20.0,
		// Missing ReceiverEmail and ReceiverName
	}
	body, _ := json.Marshal(deposit)

	svc.SendDepositNotification(body)

	assert.Equal(t, 0, len(mockEmailer.FunctionsCalled))
}
