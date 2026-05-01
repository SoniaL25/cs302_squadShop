package domain

// Deposit received
type Deposit struct {
	Amount        float64 `json:"amount"`
	ReceiverEmail string  `json:"receiver_email"`
	ReceiverName  string  `json:"receiver_name"`
	ProductName   string  `json:"product_name"`
}

type DepositEmailData struct {
	ReceiverName string
	Amount       string
	ProductName  string
}

// Leave group (50% refund)
type LeaveGroup struct {
	RefundAmount  float64 `json:"refund_amount"`
	ReceiverEmail string  `json:"receiver_email"`
	ReceiverName  string  `json:"receiver_name"`
	ProductName   string  `json:"product_name"`
}

type LeaveGroupEmailData struct {
	ReceiverName string
	RefundAmount string
	ProductName  string
}

// Delivery failed (100% refund)
type DeliveryFail struct {
	RefundAmount  float64 `json:"refund_amount"`
	ReceiverEmail string  `json:"receiver_email"`
	ReceiverName  string  `json:"receiver_name"`
	OrderID       string  `json:"order_id"`
	ProductName   string  `json:"product_name"`
}

type DeliveryFailEmailData struct {
	ReceiverName string
	RefundAmount string
	OrderID      string
	ProductName  string
}

// Delivery success (remaining payment charged)
type DeliverySuccess struct {
	Amount        float64 `json:"amount"`
	ReceiverEmail string  `json:"receiver_email"`
	ReceiverName  string  `json:"receiver_name"`
	OrderID       string  `json:"order_id"`
	ProductName   string  `json:"product_name"`
}

type DeliverySuccessEmailData struct {
	ReceiverName string
	Amount       string
	OrderID      string
	ProductName  string
}

// Transaction failed (payment could not be processed)
type TransactionFail struct {
	ReceiverEmail string  `json:"receiver_email"`
	ReceiverName  string  `json:"receiver_name"`
	ProductName   string  `json:"product_name"`
	Amount        float64 `json:"amount"`
}

type TransactionFailEmailData struct {
	ReceiverName string
	ProductName  string
	Amount       string
}
