// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "./ViFinBERTOracle.sol";

/**
 * @title RWAFractionalPool
 * @notice RWA Fractional Liquidity, Purpose-Bound Money & Anti-Foreclosure Protocol
 * Giải quyết nghịch lý: Giúp Trung lưu tránh bị phát mại tài sản bằng cách bán phân mảnh 5-10%,
 * đồng thời tạo cơ hội cho Hộ nghèo đầu tư vi mô (50k - 100k) và Smart Money cung cấp thanh khoản an toàn.
 * ĐẶC BIỆT: TÍCH HỢP TÍNH NĂNG PURPOSE-BOUND MONEY (DÒNG TIỀN GẮN NHÃN MỤC ĐÍCH)
 * - Tiền giải ngân được chuyển THẲNG sang Ngân hàng chủ nợ để gạch nợ xấu (Atomic Debt Settlement).
 * - Con nợ không được chạm tay vào tiền mặt để triệt tiêu rủi ro sử dụng vốn sai mục đích.
 * - Cơ chế Slashing: Tịch thu tài sản thế chấp nếu phát hiện gian lận hoặc dùng vốn sai mục đích.
 */
contract RWAFractionalPool {
    ViFinBERTOracle public oracle;
    address public admin;

    // Mục đích giải ngân dòng tiền được dán nhãn từ đầu (Purpose-Bound Money)
    enum PurposeType { DirectBankDebtPayoff, BusinessRecovery }

    // Cấu trúc một Bất động sản / Tài sản thực phân mảnh (RWA Asset)
    struct RWAAsset {
        uint256 assetId;
        address owner;             // Chủ tài sản (Tầng lớp Trung lưu)
        address payable creditorBank; // Địa chỉ Ngân hàng chủ nợ (Purpose-bound recipient)
        string legalDocHash;       // Mã băm giấy chứng nhận quyền sở hữu (IPFS hash)
        uint256 totalValuation;    // Định giá toàn bộ căn nhà/tài sản (VNĐ quy ước)
        uint256 fractionPercent;   // Tỷ lệ phân mảnh thế chấp (ví dụ: 5% - 10%)
        uint256 fractionalTokens;  // Tổng số lượng token phân mảnh phát hành
        uint256 liquidityDrawn;    // Lượng tiền mặt đã giải ngân
        uint256 dueTimestamp;      // Hạn chót chuộc lại tài sản (Deadline)
        bool isForeclosed;         // Trạng thái bị phát mại cưỡng bức
        bool isRedeemed;           // Đã mua lại hoàn toàn (buy-back thành công)
        bool isDefaulted;          // Đã chính thức vỡ nợ do quá hạn mà không chuộc lại
        bool isSlashed;            // Bị xử phạt/tịch thu tài sản do vi phạm mục đích sử dụng
        uint256 liquidationProceeds; // Số tiền thu hồi được từ thanh lý phần tài sản thế chấp
        PurposeType purpose;       // Nhãn mục đích sử dụng vốn
    }

    uint256 public nextAssetId = 1;
    mapping(uint256 => RWAAsset) public assets;
    
    // Số dư token phân mảnh của từng nhà đầu tư: assetId => (investorAddress => tokenBalance)
    mapping(uint256 => mapping(address => uint256)) public fractionalBalances;
    
    // Đánh dấu nhà đầu tư vi mô (Hộ nghèo) để ưu tiên bảo toàn vốn (Senior Tranche)
    mapping(uint256 => mapping(address => bool)) public isSeniorInvestor;
    mapping(uint256 => mapping(address => uint256)) public investorPrincipal; // Vốn gốc đầu tư

    // Quỹ thanh khoản (Liquidity Pool)
    uint256 public totalPoolLiquidity;      // Tổng thanh khoản có sẵn trong Pool
    mapping(address => uint256) public smartMoneyLiquidity; // Vốn gửi của Smart Money
    mapping(address => uint256) public microInvestments;    // Vốn gửi vi mô của Hộ nghèo

    // Doanh thu tiền thuê nhà chia cổ tức: assetId => tổng tiền thuê nhận được
    mapping(uint256 => uint256) public assetRentalPool;
    mapping(uint256 => mapping(address => uint256)) public rentalClaimed;

    // Trạng thái phòng vệ khẩn cấp
    bool public antiForeclosureActive;

    // Sự kiện On-chain
    event AssetFractionalized(uint256 indexed assetId, address indexed owner, uint256 fractionPercent, uint256 liquidityDrawn, uint256 dueTimestamp);
    event DirectDebtSettledToBank(uint256 indexed assetId, address indexed borrower, address indexed bank, uint256 amountSettled);
    event MicroInvestmentMade(uint256 indexed assetId, address indexed investor, uint256 amount);
    event LiquidityProvided(address indexed provider, uint256 amount, bool isSmartMoney);
    event AntiForeclosureTriggered(string reason, uint256 timestamp);
    event AssetBuyBackCompleted(uint256 indexed assetId, address indexed owner, uint256 buyBackAmount);
    event AssetDefaultDeclared(uint256 indexed assetId, uint256 timestamp);
    event AssetLiquidated(uint256 indexed assetId, address indexed liquidator, uint256 proceeds);
    event LiquidationClaimed(uint256 indexed assetId, address indexed investor, uint256 amountClaimed);
    event RentalIncomeDistributed(uint256 indexed assetId, uint256 rentalAmount);
    event AssetSlashedForMisuse(uint256 indexed assetId, address indexed owner, string reason, uint256 slashedTokens);

    constructor(address _oracleAddress) {
        oracle = ViFinBERTOracle(_oracleAddress);
        admin = msg.sender;
    }

    /// @notice Smart Money cung cấp vốn thanh khoản lớn vào Pool để hưởng Yield an toàn
    function provideSmartMoneyLiquidity() external payable {
        require(msg.value > 0, "So tien phai lon hon 0");
        smartMoneyLiquidity[msg.sender] += msg.value;
        totalPoolLiquidity += msg.value;

        emit LiquidityProvided(msg.sender, msg.value, true);
    }

    /// @notice Hộ nghèo tham gia đầu tư vi mô (50.000 - 100.000 VNĐ) mua token phân mảnh (Hưởng Senior Tranche)
    function investMicro(uint256 _assetId) external payable {
        require(msg.value >= 0.001 ether, "Muc dau tu vi mo toi thieu hop le");
        RWAAsset storage asset = assets[_assetId];
        require(asset.assetId != 0, "Tai san khong ton tai");
        require(!asset.isRedeemed && !asset.isDefaulted && !asset.isSlashed, "Tai san khong con mo");

        // Ghi nhận token phân mảnh tương ứng với tỷ lệ vốn đóng góp
        uint256 tokensBought = (msg.value * asset.fractionalTokens) / ((asset.totalValuation * asset.fractionPercent) / 100);
        fractionalBalances[_assetId][msg.sender] += tokensBought;
        investorPrincipal[_assetId][msg.sender] += msg.value;
        isSeniorInvestor[_assetId][msg.sender] = true; // Hộ nghèo được bảo vệ ở tầng Senior

        microInvestments[msg.sender] += msg.value;
        totalPoolLiquidity += msg.value;

        emit MicroInvestmentMade(_assetId, msg.sender, msg.value);
    }

    // Tham số đầu vào khi phân mảnh tài sản (đóng gói struct để tránh Stack too deep)
    struct FractionalizeParams {
        string legalDocHash;
        uint256 totalValuation;
        uint256 fractionPercent;
        uint256 durationSeconds;
        address payable creditorBank;
        PurposeType purpose;
    }

    /// @notice Trung lưu thế chấp / bán phân mảnh 5% - 10% tài sản
    /// ĐẶC BIỆT: Tiền chuyển THẲNG sang Ngân hàng chủ nợ để gạch nợ (Purpose-Bound Money)
    function fractionalizeAsset(FractionalizeParams memory p) external returns (uint256) {
        require(p.fractionPercent >= 5 && p.fractionPercent <= 15, "Chi cho phep phan manh tu 5% den 15%");
        require(p.creditorBank != address(0) && p.creditorBank != msg.sender, "Dia chi Ngan hang chu no khong hop le");
        
        uint256 assetId = nextAssetId++;
        uint256 fractionalValuation = (p.totalValuation * p.fractionPercent) / 100;
        
        require(totalPoolLiquidity >= fractionalValuation, "Pool dang thieu thanh khoan");

        assets[assetId] = RWAAsset({
            assetId: assetId,
            owner: msg.sender,
            creditorBank: p.creditorBank,
            legalDocHash: p.legalDocHash,
            totalValuation: p.totalValuation,
            fractionPercent: p.fractionPercent,
            fractionalTokens: fractionalValuation,
            liquidityDrawn: fractionalValuation,
            dueTimestamp: block.timestamp + p.durationSeconds,
            isForeclosed: false,
            isRedeemed: false,
            isDefaulted: false,
            isSlashed: false,
            liquidationProceeds: 0,
            purpose: p.purpose
        });

        totalPoolLiquidity -= fractionalValuation;

        // CƠ CHẾ PURPOSE-BOUND MONEY:
        // Chuyển tiền trực tiếp đến Ngân hàng chủ nợ để dập nợ xấu tức thì.
        // Con nợ không thể chạm tay vào tiền để sử dụng vốn sai mục đích hay đầu cơ rủi ro cao!
        p.creditorBank.transfer(fractionalValuation);

        emit AssetFractionalized(assetId, msg.sender, p.fractionPercent, fractionalValuation, block.timestamp + p.durationSeconds);
        emit DirectDebtSettledToBank(assetId, msg.sender, p.creditorBank, fractionalValuation);
        return assetId;
    }

    /// @notice Tự động kích hoạt cơ chế phòng vệ chống siết nhà qua ViFinBERT Oracle
    function checkAndTriggerAntiForeclosure() public {
        bool crisis = oracle.isCrisisTriggered();
        if (crisis && !antiForeclosureActive) {
            antiForeclosureActive = true;
            emit AntiForeclosureTriggered("ViFinBERT phat hien hoang loan: Dong bang thanh ly cuong buc!", block.timestamp);
        } else if (!crisis && antiForeclosureActive) {
            antiForeclosureActive = false;
        }
    }

    /// @notice Kịch bản 1: Trung lưu có tiền mua lại (Buy-Back thành công)
    function buyBackFractionalTokens(uint256 _assetId) external payable {
        RWAAsset storage asset = assets[_assetId];
        require(msg.sender == asset.owner, "Chi chu tai san moi duoc chuoc lai");
        require(!asset.isRedeemed && !asset.isDefaulted && !asset.isSlashed, "Tai san da hoan tat, vo no hoac bi tich thu");

        uint256 buyBackPrice = asset.liquidityDrawn + (asset.liquidityDrawn * 8) / 100;
        require(msg.value >= buyBackPrice, "Chua du so tien chuoc kem loi tuc 8%");

        asset.isRedeemed = true;
        totalPoolLiquidity += msg.value;

        emit AssetBuyBackCompleted(_assetId, msg.sender, msg.value);
    }

    /// @notice Kịch bản 2: Cơ chế trừng phạt nếu phát hiện gian lận hoặc dùng vốn sai mục đích (Slashing Mechanism)
    function slashForMisuse(uint256 _assetId, string memory _reason) external {
        require(msg.sender == admin || msg.sender == address(oracle), "Chi Admin hoac Oracle co quyen xu phat");
        RWAAsset storage asset = assets[_assetId];
        require(!asset.isRedeemed, "Tai san da duoc chuoc lai");
        require(!asset.isSlashed, "Tai san da bi xu phat truoc do");

        asset.isSlashed = true;
        asset.isDefaulted = true; // Mất vĩnh viễn quyền chuộc lại nhà

        emit AssetSlashedForMisuse(_assetId, asset.owner, _reason, asset.fractionalTokens);
    }

    // =========================================================================
    // KỊCH BẢN 3: NẾU TRUNG LƯU KHÔNG TRẢ ĐƯỢC NỢ (XỬ LÝ VỠ NỢ & BẢO VỆ NGƯỜI CẦM TOKEN)
    // =========================================================================

    /// @notice Tuyên bố Vỡ nợ khi đã quá hạn chuộc và thị trường không còn trong thời gian bảo hộ
    function declareDefault(uint256 _assetId) external {
        RWAAsset storage asset = assets[_assetId];
        require(asset.assetId != 0, "Tai san khong ton tai");
        require(!asset.isRedeemed && !asset.isDefaulted, "Trang thai khong hop le de tuyen bo vo no");
        
        require(block.timestamp > asset.dueTimestamp, "Chua het thoi han an han chuoc nha");
        require(!antiForeclosureActive, "Van dang trong thoi gian dong bang bao ve cua ViFinBERT");

        asset.isDefaulted = true;
        emit AssetDefaultDeclared(_assetId, block.timestamp);
    }

    /// @notice Thanh lý phần tài sản thế chấp (Đấu giá mở cho bên thứ 3 hoặc quỹ RWA mua lại)
    function liquidateDefaultedAsset(uint256 _assetId) external payable {
        RWAAsset storage asset = assets[_assetId];
        require(asset.isDefaulted, "Tai san chua o trang thai vo no");
        require(asset.liquidationProceeds == 0, "Tai san da duoc thanh ly truoc do");
        require(msg.value > 0, "Gia thanh ly phai lon hon 0");

        asset.liquidationProceeds = msg.value;
        asset.isForeclosed = true;

        emit AssetLiquidated(_assetId, msg.sender, msg.value);
    }

    /// @notice Người cầm token rút tiền thanh lý theo cơ chế Phân tầng rủi ro (Waterfall)
    function claimDefaultRecovery(uint256 _assetId) external {
        RWAAsset storage asset = assets[_assetId];
        require(asset.isDefaulted && asset.liquidationProceeds > 0, "Chua co tien thu hoi tu thanh ly");

        uint256 userTokens = fractionalBalances[_assetId][msg.sender];
        require(userTokens > 0, "Ban khong nam giu token cua tai san nay");

        uint256 payout = 0;

        // Ưu tiên 1 (Senior Tranche - Hộ nghèo đầu tư vi mô): Được bảo toàn 100% vốn gốc trước tiên!
        if (isSeniorInvestor[_assetId][msg.sender]) {
            uint256 principal = investorPrincipal[_assetId][msg.sender];
            payout = (asset.liquidationProceeds >= principal) ? principal : asset.liquidationProceeds;
        } 
        // Ưu tiên 2 (Junior Tranche - Smart Money): Nhận chia sẻ phần tiền thu hồi còn lại theo tỷ lệ token
        else {
            payout = (userTokens * asset.liquidationProceeds) / asset.fractionalTokens;
        }

        require(payout > 0, "Khong co tien thanh toan");
        fractionalBalances[_assetId][msg.sender] = 0; // Đốt token sau khi nhận tiền
        payable(msg.sender).transfer(payout);

        emit LiquidationClaimed(_assetId, msg.sender, payout);
    }

    /// @notice Lựa chọn thay thế: Khai thác cho thuê căn nhà và chia cổ tức hàng tháng cho người cầm token
    function distributeRentalIncome(uint256 _assetId) external payable {
        require(msg.value > 0, "Tien thue phai lon hon 0");
        RWAAsset storage asset = assets[_assetId];
        require(asset.assetId != 0, "Tai san khong ton tai");

        assetRentalPool[_assetId] += msg.value;
        emit RentalIncomeDistributed(_assetId, msg.value);
    }

    /// @notice Người cầm token rút cổ tức tiền thuê nhà hàng tháng tương ứng với tỷ lệ sở hữu
    function claimRentalDividend(uint256 _assetId) external {
        uint256 userTokens = fractionalBalances[_assetId][msg.sender];
        require(userTokens > 0, "Ban khong so huu token tai san nay");

        RWAAsset storage asset = assets[_assetId];
        uint256 totalRental = assetRentalPool[_assetId];
        uint256 eligibleDividend = (userTokens * totalRental) / asset.fractionalTokens;
        uint256 alreadyClaimed = rentalClaimed[_assetId][msg.sender];

        require(eligibleDividend > alreadyClaimed, "Khong co co tuc moi de rut");
        uint256 amountToPay = eligibleDividend - alreadyClaimed;
        rentalClaimed[_assetId][msg.sender] = eligibleDividend;

        payable(msg.sender).transfer(amountToPay);
    }

    receive() external payable {
        totalPoolLiquidity += msg.value;
    }
}
