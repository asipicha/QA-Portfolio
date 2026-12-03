using NUnit.Framework;
using NUnit.Framework.Interfaces;
using OpenQA.Selenium;
using OpenQA.Selenium.Firefox;

namespace QualityLab.Tests;

[TestFixture, NonParallelizable, Category("Selenium")]
public class SeleniumTests : LabFixture
{
    private IWebDriver? _driver;
    private WorkspacePage P = null!;
    [SetUp]
    public void StartBrowser()
    {
        var options = new FirefoxOptions();
        options.AddArgument("-headless");
        _driver = new FirefoxDriver(options);
        _driver.Manage().Window.Size = new System.Drawing.Size(1280,900);
        _driver.Manage().Timeouts().ImplicitWait = TimeSpan.Zero;
        P = new WorkspacePage(_driver);
        _driver.Navigate().GoToUrl(BaseUrl);
        P.Ready();
    }
    [TearDown]
    public void StopBrowser()
    {
        if (_driver is null) return;
        try
        {
            if(TestContext.CurrentContext.Result.Outcome.Status==TestStatus.Failed)
            {
                var dir=Environment.GetEnvironmentVariable("QA_ARTIFACTS") ?? Path.Combine(TestContext.CurrentContext.WorkDirectory,"artifacts");
                Directory.CreateDirectory(dir);
                var png=Path.Combine(dir,Guid.NewGuid().ToString("N")+".png");
                ((ITakesScreenshot)_driver).GetScreenshot().SaveAsFile(png);
                TestContext.AddTestAttachment(png,"Failure screenshot");
            }
        }
        catch(Exception ex)
        {
            TestContext.WriteLine("Diagnostic capture failed: "+ex.Message);
        }
        finally
        {
            _driver.Dispose();
            _driver=null;
        }
    }
    private void Signed() => P.Login(Username,Password);
    private void ContainsText(string text) => Assert.That(P.Text,Does.Contain(text));
    private void Error(string text) => Assert.That(P.Error,Does.Contain(text));
    private void Titles(string kind,params string[] names) => Assert.That(P.Titles(kind),Is.EqualTo(names));
    private void StartCheckout()
    {
        Signed();
        P.Add("Notebook");
        P.Nav("cart");
        P.Click("Checkout");
    }
    private void StartTasks()
    {
        Signed();
        P.Nav("tasks");
    }
    [Test]
    public void UI01_ValidLogin()
    {
        Signed();
        Assert.That(P.Heading,Is.EqualTo("Product catalog"));
        Assert.That(P.Titles("product"),Has.Length.EqualTo(5));
    }
    [Test]
    public void UI02_WrongPassword()
    {
        P.Login(Username,"wrong");
        Error("Invalid credentials");
        Assert.That(P.Heading,Is.EqualTo("Sign in"));
    }
    [Test]
    public void UI03_EmptyUsername()
    {
        P.Login("",Password);
        Error("username must contain");
    }
    [Test]
    public void UI04_EmptyPassword()
    {
        P.Login(Username,"");
        Error("password must contain");
    }
    [Test]
    public void UI05_Logout()
    {
        Signed();
        P.Click("Sign out");
        Assert.That(P.Heading,Is.EqualTo("Sign in"));
        Assert.That(P.NavigationVisible,Is.False);
    }
    [Test]
    public void UI06_RefreshSession()
    {
        Signed();
        P.Refresh();
        Assert.That(P.Heading,Is.EqualTo("Product catalog"));
    }
    [Test]
    public void UI07_LogoutRefresh()
    {
        Signed();
        P.Click("Sign out");
        P.Refresh();
        Assert.That(P.Heading,Is.EqualTo("Sign in"));
    }
    [TestCase("name",false,TestName="UI08_NameAscending")]
    [TestCase("name_desc",true,TestName="UI09_NameDescending")]
    public void NameSort(string sort,bool desc)
    {
        Signed();
        P.Select("sort",sort);
        var actual=P.Titles("product");
        Assert.That(actual,Has.Length.EqualTo(5));
        Assert.That(actual,Is.EqualTo(desc?actual.OrderByDescending(x=>x,StringComparer.Ordinal):actual.OrderBy(x=>x,StringComparer.Ordinal)));
    }
    [TestCase("price",false,TestName="UI10_PriceAscending")]
    [TestCase("price_desc",true,TestName="UI11_PriceDescending")]
    public void PriceSort(string sort,bool desc)
    {
        Signed();
        P.Select("sort",sort);
        var actual=P.Prices;
        Assert.That(actual,Has.Length.EqualTo(5));
        Assert.That(actual,Is.EqualTo(desc?actual.OrderByDescending(x=>x):actual.OrderBy(x=>x)));
    }
    [Test]
    public void UI12_SearchMatch()
    {
        Signed();
        P.Fill("search","mug");
        P.Click("Search");
        Titles("product","Travel Mug");
    }
    [Test]
    public void UI13_SearchNoMatch()
    {
        Signed();
        P.Fill("search","impossible");
        P.Click("Search");
        ContainsText("No products found");
    }
    [Test]
    public void UI14_SearchCaseInsensitive()
    {
        Signed();
        P.Fill("search","NOTEBOOK");
        P.Click("Search");
        Titles("product","Notebook");
    }
    [Test]
    public void UI15_EmptyCart()
    {
        Signed();
        P.Nav("cart");
        ContainsText("Your cart is empty");
        ContainsText("Total: $0.00");
        Assert.That(P.Badge,Is.Zero);
    }
    [Test]
    public void UI16_AddCart()
    {
        Signed();
        P.Add("Notebook");
        P.Nav("cart");
        Titles("cart","Notebook");
        ContainsText("Total: $5.99");
        Assert.That(P.Badge,Is.EqualTo(1));
    }
    [Test]
    public void UI17_RepeatedAdd()
    {
        Signed();
        P.Add("Notebook");
        P.Add("Notebook");
        P.Nav("cart");
        Assert.That(P.Value("quantity-2"),Is.EqualTo("2"));
        ContainsText("Total: $11.98");
        Assert.That(P.Badge,Is.EqualTo(2));
    }
    [Test]
    public void UI18_MultipleCartProducts()
    {
        Signed();
        P.Add("Notebook");
        P.Add("Desk Lamp");
        P.Nav("cart");
        Titles("cart","Desk Lamp","Notebook");
        ContainsText("Total: $30.98");
        Assert.That(P.Badge,Is.EqualTo(2));
    }
    [Test]
    public void UI19_UpdateQuantity()
    {
        Signed();
        P.Add("Notebook");
        P.Nav("cart");
        P.Fill("quantity-2","3");
        P.Click("Update Notebook");
        ContainsText("Total: $17.97");
        Assert.That(P.Badge,Is.EqualTo(3));
    }
    [Test]
    public void UI20_InvalidQuantity()
    {
        Signed();
        P.Add("Notebook");
        P.Nav("cart");
        P.Fill("quantity-2","0");
        P.Click("Update Notebook");
        Error("Quantity must be 1-10");
        Assert.That(P.Badge,Is.EqualTo(1));
    }
    [Test]
    public void UI21_RemoveItem()
    {
        Signed();
        P.Add("Notebook");
        P.Nav("cart");
        P.Click("Remove Notebook");
        ContainsText("Your cart is empty");
        Assert.That(P.Badge,Is.Zero);
    }
    [Test]
    public void UI22_CartPersistence()
    {
        Signed();
        P.Add("Notebook");
        P.Refresh();
        P.Nav("cart");
        Titles("cart","Notebook");
        Assert.That(P.Badge,Is.EqualTo(1));
    }
    [Test]
    public void UI23_CheckoutSuccess()
    {
        StartCheckout();
        P.Checkout();
        Assert.That(P.Heading,Is.EqualTo("Order confirmed"));
        ContainsText("Paid $5.99");
        Assert.That(P.Badge,Is.Zero);
    }
    [Test]
    public void UI24_MissingCustomer()
    {
        StartCheckout();
        P.Checkout(customer:"");
        Error("customer must contain");
        Assert.That(P.Heading,Is.EqualTo("Checkout"));
    }
    [Test]
    public void UI25_InvalidPostal()
    {
        StartCheckout();
        P.Checkout(postal:"!");
        Error("postal_code must contain");
        Assert.That(P.Badge,Is.EqualTo(1));
    }
    [Test]
    public void UI26_CancelCheckout()
    {
        StartCheckout();
        P.Click("Cancel");
        Assert.That(P.Heading,Is.EqualTo("Shopping cart"));
        Assert.That(P.Badge,Is.EqualTo(1));
    }
    [Test]
    public void UI27_OrderHistory()
    {
        StartCheckout();
        P.Checkout();
        P.Nav("orders");
        Assert.That(P.Titles("order"),Has.Length.EqualTo(1));
        ContainsText("$5.99");
    }
    [Test]
    public void UI28_EmptyOrderHistory()
    {
        Signed();
        P.Nav("orders");
        ContainsText("No orders yet");
    }
    [Test]
    public void UI29_EmptyTasks()
    {
        StartTasks();
        ContainsText("No tasks found");
    }
    [Test]
    public void UI30_CreateTask()
    {
        StartTasks();
        P.AddTask("Review release","Check logs","high");
        Titles("task","Review release");
        ContainsText("Check logs");
        ContainsText("Priority: high");
    }
    [Test]
    public void UI31_WhitespaceTask()
    {
        StartTasks();
        P.AddTask("   ");
        Error("title must contain");
        Titles("task");
    }
    [Test]
    public void UI32_TrimTask()
    {
        StartTasks();
        P.AddTask("  Review release  ");
        Titles("task","Review release");
    }
    [Test]
    public void UI33_CompleteTask()
    {
        StartTasks();
        P.AddTask("Review");
        P.Click("Complete Review");
        ContainsText("Status: done");
    }
    [Test]
    public void UI34_ReopenTask()
    {
        StartTasks();
        P.AddTask("Review");
        P.Click("Complete Review");
        P.Click("Reopen Review");
        ContainsText("Status: open");
    }
    private void FilterTasks(string filter,string title)
    {
        StartTasks();
        P.AddTask("Done");
        P.AddTask("Open");
        P.Click("Complete Done");
        P.Select("task-filter",filter);
        Titles("task",title);
    }
    [Test]
    public void UI35_FilterOpen()=>FilterTasks("open","Open");
    [Test]
    public void UI36_FilterDone()=>FilterTasks("done","Done");
    [Test]
    public void UI37_EditTask()
    {
        StartTasks();
        P.AddTask("Old");
        P.Click("Edit Old");
        P.Fill("title","New");
        P.Click("Save task");
        Titles("task","New");
    }
    [Test]
    public void UI38_CancelEdit()
    {
        StartTasks();
        P.AddTask("Old");
        P.Click("Edit Old");
        P.Fill("title","New");
        P.Click("Cancel");
        Titles("task","Old");
    }
    [Test]
    public void UI39_DeleteTarget()
    {
        StartTasks();
        P.AddTask("Keep");
        P.AddTask("Remove");
        P.Click("Delete Remove");
        Titles("task","Keep");
    }
    [Test]
    public void UI40_TaskPersistence()
    {
        StartTasks();
        P.AddTask("Persist");
        P.Click("Complete Persist");
        P.Refresh();
        P.Nav("tasks");
        Titles("task","Persist");
        ContainsText("Status: done");
    }
}
