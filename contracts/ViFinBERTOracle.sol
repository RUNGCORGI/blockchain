// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

/**
 * @title ViFinBERTOracle
 * @notice Oracle cập nhật chỉ số tâm lý thị trường & rủi ro vĩ mô từ mô hình PhoBERT/ViFinBERT
 */
contract ViFinBERTOracle {
    address public admin;
    int256 public latestSentimentScore; // Nhân 10000 (Ví dụ: -0.015 -> -150)
    int256 public deltaSentiment;        // Tốc độ thay đổi tâm lý
    uint256 public macroRiskIndex;      // Thang điểm 0 - 100
    uint256 public lastUpdated;

    event MacroSentimentUpdated(int256 sentimentScore, int256 deltaSent, uint256 riskIndex, uint256 timestamp);

    modifier onlyAdmin() {
        require(msg.sender == admin, "Chi Admin duoc cap nhat Oracle");
        _;
    }

    constructor() {
        admin = msg.sender;
        latestSentimentScore = 2500; // Khởi điểm bình thường (+0.25)
        macroRiskIndex = 20;
        lastUpdated = block.timestamp;
    }

    function updateMacroSentiment(int256 _sentimentScore, int256 _deltaSent, uint256 _riskIndex) external onlyAdmin {
        latestSentimentScore = _sentimentScore;
        deltaSentiment = _deltaSent;
        macroRiskIndex = _riskIndex;
        lastUpdated = block.timestamp;

        emit MacroSentimentUpdated(_sentimentScore, _deltaSent, _riskIndex, block.timestamp);
    }

    /// @notice Kiểm tra thị trường có đang trong khủng hoảng / hoảng loạn cực độ không
    function isCrisisTriggered() external view returns (bool) {
        // Khủng hoảng kích hoạt khi tâm lý sụt giảm nhanh (Delta < -50 tức < -0.005) hoặc rủi ro vĩ mô > 65
        return (deltaSentiment < -50 || macroRiskIndex >= 65);
    }
}
